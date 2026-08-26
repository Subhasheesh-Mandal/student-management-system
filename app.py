from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "student-management-project-key"

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "students.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reg_no TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            class_name TEXT NOT NULL,
            section TEXT NOT NULL,
            maths REAL NOT NULL,
            physics REAL NOT NULL,
            biology REAL NOT NULL,
            english REAL NOT NULL,
            python REAL NOT NULL,
            mobile_number TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def calculate_result(student):
    marks = [
        student["maths"],
        student["physics"],
        student["biology"],
        student["english"],
        student["python"],
    ]
    total = sum(marks)
    percentage = total / 5
    # A subject must also have at least 33 marks to pass.
    passed = all(mark >= 33 for mark in marks) and percentage >= 33

    if percentage > 90:
        grade = "A+"
    elif percentage > 80:
        grade = "A"
    elif percentage > 70:
        grade = "B"
    elif percentage > 60:
        grade = "C"
    elif percentage > 50:
        grade = "D"
    elif percentage >= 33:
        grade = "E"
    else:
        grade = "F"

    return total, percentage, grade, "PASS" if passed else "FAIL"


def validate_student_form(form):
    required = [
        "reg_no", "name", "age", "gender", "class_name", "section",
        "maths", "physics", "biology", "english", "python", "mobile_number"
    ]

    for field in required:
        if not form.get(field, "").strip():
            return False, f"{field.replace('_', ' ').title()} is required."

    try:
        age = int(form["age"])
        if not 1 <= age <= 100:
            return False, "Age must be between 1 and 100."

        for subject in ["maths", "physics", "biology", "english", "python"]:
            mark = float(form[subject])
            if not 0 <= mark <= 100:
                return False, "Marks must be between 0 and 100."
    except ValueError:
        return False, "Age and marks must contain valid numbers."

    if not form["mobile_number"].isdigit() or len(form["mobile_number"]) != 10:
        return False, "Mobile number must contain exactly 10 digits."

    return True, ""


@app.route("/")
def index():
    conn = get_db()
    total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    rows = conn.execute("SELECT * FROM students").fetchall()
    passed_students = sum(1 for student in rows if calculate_result(student)[3] == "PASS")
    failed_students = total_students - passed_students
    recent_students = conn.execute("SELECT * FROM students ORDER BY id DESC LIMIT 5").fetchall()
    conn.close()
    return render_template("index.html", total_students=total_students, passed_students=passed_students, failed_students=failed_students, recent_students=recent_students)


@app.route("/students")
def students():
    search = request.args.get("search", "").strip()
    conn = get_db()

    if search:
        rows = conn.execute("""
            SELECT * FROM students
            WHERE reg_no LIKE ? OR name LIKE ? OR class_name LIKE ?
            ORDER BY id DESC
        """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
    else:
        rows = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()

    conn.close()
    return render_template("students.html", students=rows, search=search, calculate_result=calculate_result)


@app.route("/student/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        valid, message = validate_student_form(request.form)
        if not valid:
            flash(message, "danger")
            return render_template("student_form.html", student=request.form, title="Add Student")

        data = (
            request.form["reg_no"].strip(),
            request.form["name"].strip(),
            int(request.form["age"]),
            request.form["gender"],
            request.form["class_name"].strip(),
            request.form["section"].strip(),
            float(request.form["maths"]),
            float(request.form["physics"]),
            float(request.form["biology"]),
            float(request.form["english"]),
            float(request.form["python"]),
            request.form["mobile_number"].strip()
        )

        conn = get_db()
        try:
            conn.execute("""
                INSERT INTO students
                (reg_no, name, age, gender, class_name, section,
                 maths, physics, biology, english, python, mobile_number)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, data)
            conn.commit()
            flash("Student added successfully.", "success")
            return redirect(url_for("students"))
        except sqlite3.IntegrityError:
            flash("Registration number already exists.", "danger")
        finally:
            conn.close()

        return render_template("student_form.html", student=request.form, title="Add Student")

    return render_template("student_form.html", student={}, title="Add Student")


@app.route("/student/<int:student_id>")
def student_details(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    conn.close()
    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for("students"))
    total, percentage, grade, result = calculate_result(student)
    return render_template("student_details.html", student=student, total=total, percentage=percentage, grade=grade, result=result)


@app.route("/student/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db()
    existing = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()

    if not existing:
        conn.close()
        flash("Student not found.", "danger")
        return redirect(url_for("students"))

    if request.method == "POST":
        valid, message = validate_student_form(request.form)
        if not valid:
            conn.close()
            flash(message, "danger")
            return render_template("student_form.html", student=request.form, title="Edit Student")

        try:
            conn.execute("""
                UPDATE students SET
                    reg_no=?, name=?, age=?, gender=?, class_name=?, section=?,
                    maths=?, physics=?, biology=?, english=?, python=?, mobile_number=?
                WHERE id=?
            """, (
                request.form["reg_no"].strip(),
                request.form["name"].strip(),
                int(request.form["age"]),
                request.form["gender"],
                request.form["class_name"].strip(),
                request.form["section"].strip(),
                float(request.form["maths"]),
                float(request.form["physics"]),
                float(request.form["biology"]),
                float(request.form["english"]),
                float(request.form["python"]),
                request.form["mobile_number"].strip(),
                student_id
            ))
            conn.commit()
            flash("Student updated successfully.", "success")
            return redirect(url_for("students"))
        except sqlite3.IntegrityError:
            flash("Registration number already belongs to another student.", "danger")
        finally:
            conn.close()

        return render_template("student_form.html", student=request.form, title="Edit Student")

    conn.close()
    return render_template("student_form.html", student=existing, title="Edit Student")


@app.route("/student/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    flash("Student deleted successfully.", "success")
    return redirect(url_for("students"))


@app.route("/student/<int:student_id>/result")
def student_result(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    conn.close()

    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for("students"))

    total, percentage, grade, result = calculate_result(student)
    return render_template(
        "result.html",
        student=student,
        total=total,
        percentage=percentage,
        grade=grade,
        result=result
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
