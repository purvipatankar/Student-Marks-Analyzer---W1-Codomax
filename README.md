<h1 align="center">📊 Student Marks Analyzer</h1>

<p align="center">
  A full stack web app where teachers manage student marks and students view only their own results.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-Web%20App-000000?logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/HTML%20%26%20CSS-Frontend-E34F26?logo=html5&logoColor=white" alt="HTML and CSS">
</p>

---

## ✨ Features

| 👩‍🏫 Teacher | 🎓 Student |
|---|---|
| Add, edit and delete students | View only their own marks |
| Search by name or ID | See total, average, grade and pass/fail |
| Class stats: total, passed, failed, average | Compare marks with the class average |
| Marks validated between 0 and 100 | Page auto-refreshes every 30 seconds |

**Also included:**
- 🔐 Role-based access: students cannot open teacher pages
- 🔑 Passwords stored as secure hashes, not plain text
- 📥 100 real student records imported from a Kaggle dataset

---

## 🖼️ Screenshots

### Login page<img width="1600" height="726" alt="image" src="https://github.com/user-attachments/assets/111c55e8-1cca-4b87-8954-c592742f8f9a" />


### Teacher dashboard
<img width="1600" height="738" alt="image" src="https://github.com/user-attachments/assets/7f6e0e56-2d99-4384-87c5-a2e03811b60c" />


### Student view
<img width="1600" height="729" alt="image" src="https://github.com/user-attachments/assets/43e5837b-5812-4930-9517-17477100d331" />


---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python |
| Backend | Flask |
| Database | SQLite |
| Frontend | HTML, CSS, Jinja templates |
| Data | Kaggle: Students Performance in Exams |

---

## 🚀 Run it locally

**1. Download the dataset**

Get **Students Performance in Exams** from [Kaggle](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams) and save it as `data/StudentsPerformance.csv`.

**2. Install requirements**
```bash
pip install -r requirements.txt
```

**3. Import the data and create logins**
```bash
python import_data.py
```

**4. Start the app**
```bash
python app.py
```

**5. Open** 👉 http://127.0.0.1:5000

---

## 🔑 Demo logins

| Role | Username | Password |
|---|---|---|
| Teacher | `teacher` | `teacher123` |
| Student | `S001` to `S100` | `student123` |

> ⚠️ These are demo credentials for local use only. Change them before hosting the app anywhere public.

---

## 📁 Project structure

<details>
<summary>Click to expand</summary>

```
student-marks-analyzer/
├── app.py              # Flask routes, login and role checks
├── analyzer.py         # total, average, grade and pass/fail logic
├── database.py         # SQLite connection and tables
├── import_data.py      # loads the Kaggle CSV into the database
├── requirements.txt    # Python packages
├── data/               # put the Kaggle CSV here
├── static/
│   └── style.css       # styling
└── templates/
    ├── base.html
    ├── login.html
    ├── teacher_dashboard.html
    ├── student_form.html
    └── student_view.html
```
</details>

---

## 🎯 What I learned

- Building routes, forms and templates with Flask
- Storing and updating data with SQLite
- Role-based login using sessions and hashed passwords
- Importing a real-world dataset into a database
- Structuring a small full stack project

---

## 🙏 Credits

Exam score data comes from the Kaggle dataset **Students Performance in Exams**. Student names and IDs are generated during import.
