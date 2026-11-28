# شرح جزء Application Developer للمناقشة

## شرح مختصر بالعربي
أنا مسؤول عن تطوير تطبيق SecureLearn باستخدام Python Flask. التطبيق عبارة عن اختبار توعية بالأمن السيبراني، المستخدم يدخل اسمه ويجاوب على أسئلة اختيار من متعدد. بعد الإرسال، التطبيق يحسب الدرجة تلقائيًا ويعرض الإجابات الصحيحة مع شرح مختصر. ربطت التطبيق بقاعدة بيانات PostgreSQL لتخزين الأسئلة ونتائج المستخدمين والإجابات.

## English script
"My role is the Application Developer. I developed SecureLearn using Python Flask. It is a cybersecurity awareness quiz platform. Users answer multiple-choice questions, receive an automatically calculated score, and review correct answers with explanations. The application uses PostgreSQL to store quiz questions and submitted results."

## أسئلة متوقعة
**1. What is your responsibility?**  
I develop the application logic, user interface, and database integration.

**2. Which technologies did you use?**  
Python Flask, HTML, CSS, PostgreSQL, and psycopg.

**3. What happens when a user submits the quiz?**  
The application checks the answers, calculates the score, stores the result and selected answers in PostgreSQL, then displays feedback.

**4. Why do you use PostgreSQL?**  
To store quiz questions and results persistently, so the data remains available after the application restarts.

**5. What is outside your role?**  
Virtual machine preparation, Docker containers, Kubernetes deployment, and hybrid integration are handled by other team roles.
