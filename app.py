import os
import time
from pathlib import Path
from threading import Lock

import psycopg
from flask import Flask, render_template, request, redirect, url_for, flash
from psycopg.rows import dict_row

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-before-production")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://securelearn_app:YOUR_PASSWORD@localhost:5432/securelearn_db",
)

_database_initialized = False
_database_init_lock = Lock()


def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=5)


def execute_sql_file(cursor, filename):
    """Execute semicolon-separated SQL statements from a project SQL file."""
    sql = (BASE_DIR / filename).read_text(encoding="utf-8")
    for statement in sql.split(";"):
        statement = statement.strip()
        if statement:
            cursor.execute(statement)


def initialize_database():
    """Create tables and load the seed data in one database transaction."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            execute_sql_file(cur, "schema.sql")
            execute_sql_file(cur, "seed.sql")


def ensure_database_initialized():
    """Initialize once per worker, retrying while PostgreSQL is starting up."""
    global _database_initialized
    if _database_initialized:
        return

    with _database_init_lock:
        if _database_initialized:
            return

        delays = (0, 1, 2, 4, 8)
        last_error = None
        for delay in delays:
            if delay:
                time.sleep(delay)
            try:
                initialize_database()
                _database_initialized = True
                app.logger.info("SecureLearn database is ready.")
                return
            except psycopg.OperationalError as exc:
                last_error = exc
                app.logger.warning("Database is not ready yet; retrying: %s", exc)
            except Exception as exc:
                last_error = exc
                app.logger.exception("Database initialization failed.")
                break

        raise RuntimeError("Could not initialize the database.") from last_error


@app.before_request
def prepare_database():
    try:
        ensure_database_initialized()
    except Exception:
        if request.endpoint == "health":
            return {"application": "ok", "database": "unavailable"}, 503
        return render_template("error.html"), 503


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/quiz")
def quiz():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""SELECT id, question_text, options
                               FROM questions ORDER BY id""")
                questions = cur.fetchall()
        return render_template("quiz.html", questions=questions)
    except Exception:
        app.logger.exception("Could not load quiz questions.")
        return render_template("error.html"), 503


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("participant_name", "").strip()
    if not name:
        flash("Please enter your name before submitting.", "error")
        return redirect(url_for("quiz"))
    name = name[:100]

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""SELECT id, correct_option
                               FROM questions ORDER BY id""")
                questions = cur.fetchall()
                if not questions:
                    flash("No quiz questions are available yet.", "error")
                    return redirect(url_for("quiz"))

                answers = []
                score = 0
                for question in questions:
                    raw = request.form.get(f"question_{question['id']}", "")
                    try:
                        selected = int(raw)
                    except (TypeError, ValueError):
                        selected = -1
                    correct = selected == question["correct_option"]
                    score += int(correct)
                    answers.append((question["id"], selected, correct))

                cur.execute(
                    """INSERT INTO quiz_results
                       (participant_name, score, total_questions)
                       VALUES (%s, %s, %s) RETURNING id""",
                    (name, score, len(questions)),
                )
                result_id = cur.fetchone()["id"]

                for question_id, selected, correct in answers:
                    cur.execute(
                        """INSERT INTO result_answers
                           (result_id, question_id, selected_option, is_correct)
                           VALUES (%s, %s, %s, %s)""",
                        (result_id, question_id, selected, correct),
                    )
        return redirect(url_for("result", result_id=result_id))
    except Exception:
        app.logger.exception("Could not save quiz submission.")
        return render_template("error.html"), 503


@app.route("/results/<int:result_id>")
def result(result_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""SELECT id, participant_name, score,
                                      total_questions, submitted_at
                               FROM quiz_results WHERE id = %s""", (result_id,))
                result_row = cur.fetchone()
                if result_row is None:
                    return "Result not found", 404
                cur.execute("""
                    SELECT q.question_text, q.options, q.correct_option,
                           q.explanation, ra.selected_option, ra.is_correct
                    FROM result_answers ra
                    JOIN questions q ON q.id = ra.question_id
                    WHERE ra.result_id = %s
                    ORDER BY q.id
                """, (result_id,))
                answers = cur.fetchall()
        return render_template("result.html", result=result_row, answers=answers)
    except Exception:
        app.logger.exception("Could not load quiz result.")
        return render_template("error.html"), 503


@app.route("/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        return {"application": "ok", "database": "connected"}, 200
    except Exception:
        return {"application": "ok", "database": "unavailable"}, 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
