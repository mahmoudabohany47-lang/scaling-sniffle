# SecureLearn – Application Developer Part

**Course:** CET 322 – Introduction to Cloud Computing  
**Project:** SecureLearn – Security Awareness Quiz Platform  
**Role:** Application Developer

## 1. What this application does
SecureLearn is a small web-based cybersecurity-awareness quiz. A participant enters a name, answers multiple-choice questions, submits the quiz, receives an automatically calculated score, and reviews the correct answers with short explanations.

## 2. Application Developer responsibilities
- Develop the Python Flask web application.
- Build the user interface with HTML and CSS.
- Handle quiz submissions and score calculation.
- Integrate the application with PostgreSQL.
- Save quiz results and individual answers.
- Retrieve saved results and display answer feedback.

## 3. Technology used
- Python + Flask: application logic and web routes.
- HTML: page structure.
- CSS: responsive user interface.
- PostgreSQL: persistent storage.
- psycopg: Python-to-PostgreSQL connection.
- Gunicorn: production WSGI server.

## 4. Database structure and initialization
The PostgreSQL database is named `securelearn_db` and the application database user is `securelearn_app`.

The project contains two SQL files:
- `schema.sql`: creates the `questions`, `quiz_results`, and `result_answers` tables.
- `seed.sql`: inserts the sample quiz questions only when the `questions` table is empty.

Database initialization runs automatically before the first application request. This works with both the Flask development server and WSGI servers such as Gunicorn. If PostgreSQL is still starting, the application retries initialization with delays before returning a service-unavailable response. The SQL setup is safe to run again.

## 5. Run locally
1. Install Python 3.10 or newer and PostgreSQL.
2. Create the application role and database in PostgreSQL (replace the example password):
   ```sql
   CREATE USER securelearn_app WITH PASSWORD 'YOUR_PASSWORD';
   CREATE DATABASE securelearn_db OWNER securelearn_app;
   ```
3. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\\Scripts\\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```
4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and set the values for your environment. The application reads environment variables; load the `.env` values in your shell or deployment platform. Example `DATABASE_URL`:
   ```text
   postgresql://securelearn_app:YOUR_PASSWORD@localhost:5432/securelearn_db
   ```
6. Start the development server:
   ```bash
   python app.py
   ```
7. Open `http://127.0.0.1:5000` in a browser.
8. Check database connectivity at `http://127.0.0.1:5000/health`.

## 6. Run with Gunicorn (production-style)
Set `DATABASE_URL` and `SECRET_KEY` in the environment, then run:
```bash
gunicorn --bind 0.0.0.0:5000 app:app
```
The first request triggers database initialization in each worker. PostgreSQL must be reachable and the `securelearn_app` role must own the `securelearn_db` database or have permission to create tables in it.

## 7. Important scope notes
This is the application component only. It does not include VM setup, Docker image creation, Kubernetes deployment, or the hybrid deployment comparison; those belong to other team roles. The quiz uses synthetic sample content. User authentication, threat-intelligence features, and advanced analytics are outside the proposal scope.

## 8. Before the final demonstration
- Confirm PostgreSQL is running.
- Set the correct `DATABASE_URL` and `SECRET_KEY`.
- Start the Flask application or Gunicorn.
- Open the home page and submit a sample quiz.
- Show the score and answer explanations.
- Show that the result is saved in PostgreSQL.
- Open `/health` and confirm the database reports `connected`.
