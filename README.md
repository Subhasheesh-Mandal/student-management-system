# Student Management System

A college mini-project built with Python Flask and SQLite.

## Features

- Add student
- View all students
- Search students
- Update student
- Delete student
- Store student records in SQLite
- Enter marks for five subjects
- Automatic total and percentage calculation
- Automatic grade calculation
- Pass/fail calculation
- Printable report card
- Input validation
- Responsive web interface

## Technology Used

- Python
- Flask
- SQLite
- HTML5
- CSS3
- Jinja2

## How to Run

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start the application:

```bash
python app.py
```

5. Open the address shown in the terminal, normally:

```text
http://127.0.0.1:5000
```

The `students.db` file is created automatically the first time the application runs.

## Result Rules

- More than 90%: A+
- More than 80%: A
- More than 70%: B
- More than 60%: C
- More than 50%: D
- 33% to 50%: E
- Below 33%: F

A student passes only when the overall percentage is at least 33% and every subject has at least 33 marks.

## Project Structure

student_management_system/
- app.py
- requirements.txt
- README.md
- students.db (created automatically)
- templates/
  - base.html
  - index.html
  - students.html
  - student_form.html
  - result.html
- static/
  - style.css
