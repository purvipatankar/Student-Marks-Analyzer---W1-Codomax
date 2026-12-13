import csv
from werkzeug.security import generate_password_hash
from database import get_connection, init_db

CSV_FILE = "data/StudentsPerformance.csv"
LIMIT = 100  # how many students to import


def main():
    init_db()
    conn = get_connection()

    # Create the teacher account
    conn.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("teacher", generate_password_hash("teacher123"), "teacher"),
    )

    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=1):
            if i > LIMIT:
                break

            student_id = f"S{i:03d}"
            name = f"Student {i}"

            conn.execute(
                """INSERT OR IGNORE INTO students
                   (student_id, name, gender, math, reading, writing)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    student_id,
                    name,
                    row["gender"],
                    int(row["math score"]),
                    int(row["reading score"]),
                    int(row["writing score"]),
                ),
            )
            conn.execute(
                "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (student_id, generate_password_hash("student123"), "student"),
            )

    conn.commit()
    conn.close()
    print("Done! Imported data and created logins.")


if __name__ == "__main__":
    main()