import sqlite3
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from analyzer import analyze
from database import get_connection, init_db

app = Flask(__name__)
app.secret_key = "change-this-to-a-long-random-string"

DEFAULT_STUDENT_PASSWORD = "student123"

init_db()


# ---------- helpers ----------
def login_required(role):
    """Only allow users with the given role to open a page."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "role" not in session:
                return redirect(url_for("login"))
            if session["role"] != role:
                flash("You are not allowed to open that page.", "error")
                return redirect(url_for("home"))
            return f(*args, **kwargs)
        return wrapper
    return decorator


def read_marks(form):
    """Return [math, reading, writing] or None if invalid."""
    try:
        marks = [int(form["math"]), int(form["reading"]), int(form["writing"])]
    except (ValueError, KeyError):
        return None
    for m in marks:
        if m < 0 or m > 100:
            return None
    return marks


# ---------- auth ----------
@app.route("/")
def home():
    if session.get("role") == "teacher":
        return redirect(url_for("teacher_dashboard"))
    if session.get("role") == "student":
        return redirect(url_for("my_marks"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("home"))

        flash("Invalid username or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- teacher ----------
@app.route("/teacher")
@login_required("teacher")
def teacher_dashboard():
    search = request.args.get("search", "").strip()
    conn = get_connection()
    if search:
        like = f"%{search}%"
        rows = conn.execute(
            "SELECT * FROM students WHERE name LIKE ? OR student_id LIKE ? ORDER BY student_id",
            (like, like),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM students ORDER BY student_id").fetchall()
    conn.close()

    students = []
    for row in rows:
        data = dict(row)
        data.update(analyze(row["math"], row["reading"], row["writing"]))
        students.append(data)

    total = len(students)
    passed = sum(1 for s in students if s["result"] == "Pass")
    class_avg = round(sum(s["average"] for s in students) / total, 2) if total else 0

    return render_template(
        "teacher_dashboard.html",
        students=students,
        total=total,
        passed=passed,
        failed=total - passed,
        class_avg=class_avg,
        search=search,
    )


@app.route("/teacher/add", methods=["GET", "POST"])
@login_required("teacher")
def add_student():
    if request.method == "POST":
        student_id = request.form["student_id"].strip().upper()
        name = request.form["name"].strip()
        gender = request.form["gender"]
        marks = read_marks(request.form)

        if not student_id or not name or marks is None:
            flash("Fill in all fields. Marks must be between 0 and 100.", "error")
            return render_template("student_form.html", student=request.form, mode="add")

        conn = get_connection()
        try:
            conn.execute(
                """INSERT INTO students (student_id, name, gender, math, reading, writing)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (student_id, name, gender, *marks),
            )
            conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'student')",
                (student_id, generate_password_hash(DEFAULT_STUDENT_PASSWORD)),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            flash("That student ID already exists.", "error")
            return render_template("student_form.html", student=request.form, mode="add")
        conn.close()

        flash(f"Added {name}. Login: {student_id} / {DEFAULT_STUDENT_PASSWORD}", "success")
        return redirect(url_for("teacher_dashboard"))

    return render_template("student_form.html", student={}, mode="add")


@app.route("/teacher/edit/<student_id>", methods=["GET", "POST"])
@login_required("teacher")
def edit_student(student_id):
    conn = get_connection()
    student = conn.execute(
        "SELECT * FROM students WHERE student_id = ?", (student_id,)
    ).fetchone()

    if student is None:
        conn.close()
        flash("Student not found.", "error")
        return redirect(url_for("teacher_dashboard"))

    if request.method == "POST":
        name = request.form["name"].strip()
        gender = request.form["gender"]
        marks = read_marks(request.form)

        if not name or marks is None:
            conn.close()
            flash("Fill in all fields. Marks must be between 0 and 100.", "error")
            form_data = dict(request.form)
            form_data["student_id"] = student_id
            return render_template("student_form.html", student=form_data, mode="edit")

        conn.execute(
            """UPDATE students SET name = ?, gender = ?, math = ?, reading = ?, writing = ?
               WHERE student_id = ?""",
            (name, gender, *marks, student_id),
        )
        conn.commit()
        conn.close()
        flash("Student updated.", "success")
        return redirect(url_for("teacher_dashboard"))

    conn.close()
    return render_template("student_form.html", student=dict(student), mode="edit")


@app.route("/teacher/delete/<student_id>", methods=["POST"])
@login_required("teacher")
def delete_student(student_id):
    conn = get_connection()
    conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
    conn.execute("DELETE FROM users WHERE username = ? AND role = 'student'", (student_id,))
    conn.commit()
    conn.close()
    flash("Student deleted.", "success")
    return redirect(url_for("teacher_dashboard"))


# ---------- student ----------
@app.route("/my-marks")
@login_required("student")
def my_marks():
    conn = get_connection()
    student = conn.execute(
        "SELECT * FROM students WHERE student_id = ?", (session["username"],)
    ).fetchone()
    class_avg = conn.execute(
        "SELECT AVG(math) AS math, AVG(reading) AS reading, AVG(writing) AS writing FROM students"
    ).fetchone()
    conn.close()

    if student is None:
        flash("No marks found for your account yet.", "error")
        return render_template("student_view.html", student=None)

    result = analyze(student["math"], student["reading"], student["writing"])
    averages = {
        "math": round(class_avg["math"], 1),
        "reading": round(class_avg["reading"], 1),
        "writing": round(class_avg["writing"], 1),
    }
    return render_template(
        "student_view.html", student=student, result=result, class_avg=averages
    )


if __name__ == "__main__":
    app.run(debug=True)