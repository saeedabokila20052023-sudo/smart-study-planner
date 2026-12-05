import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).resolve().parent / "study.db"


def connect():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT NOT NULL,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT,
            deadline TEXT NOT NULL,
            priority TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            total_marks REAL NOT NULL,
            obtained_marks REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# SUBJECTS

def add_subject(name, description=""):
    conn = connect()
    conn.execute(
        "INSERT INTO subjects (name, description) VALUES (?, ?)",
        (name, description)
    )
    conn.commit()
    conn.close()


def get_subjects():
    conn = connect()
    data = conn.execute(
        "SELECT * FROM subjects ORDER BY name"
    ).fetchall()
    conn.close()
    return data


def delete_subject(subject_id):
    conn = connect()
    conn.execute(
        "DELETE FROM subjects WHERE id = ?", (subject_id,)
    )
    conn.commit()
    conn.close()


# STUDY SCHEDULE

def add_schedule(day, subject, topic, start_time, end_time):
    conn = connect()
    conn.execute("""
        INSERT INTO schedule
        (day, subject, topic, start_time, end_time)
        VALUES (?, ?, ?, ?, ?)
    """, (day, subject, topic, start_time, end_time))
    conn.commit()
    conn.close()


def get_schedule():
    conn = connect()
    data = conn.execute("""
        SELECT * FROM schedule
        ORDER BY
        CASE day
            WHEN 'Saturday' THEN 1
            WHEN 'Sunday' THEN 2
            WHEN 'Monday' THEN 3
            WHEN 'Tuesday' THEN 4
            WHEN 'Wednesday' THEN 5
            WHEN 'Thursday' THEN 6
            WHEN 'Friday' THEN 7
        END,
        start_time
    """).fetchall()
    conn.close()
    return data


def delete_schedule(schedule_id):
    conn = connect()
    conn.execute(
        "DELETE FROM schedule WHERE id = ?", (schedule_id,)
    )
    conn.commit()
    conn.close()


# TASKS

def add_task(title, subject, description, deadline, priority):
    conn = connect()
    conn.execute("""
        INSERT INTO tasks
        (title, subject, description, deadline, priority)
        VALUES (?, ?, ?, ?, ?)
    """, (title, subject, description, deadline, priority))
    conn.commit()
    conn.close()


def get_tasks():
    conn = connect()
    data = conn.execute("""
        SELECT * FROM tasks
        ORDER BY completed ASC, deadline ASC
    """).fetchall()
    conn.close()
    return data


def update_task(task_id, title, subject, description, deadline, priority):
    conn = connect()
    conn.execute("""
        UPDATE tasks
        SET title = ?, subject = ?, description = ?,
            deadline = ?, priority = ?
        WHERE id = ?
    """, (title, subject, description, deadline, priority, task_id))
    conn.commit()
    conn.close()


def toggle_task(task_id, completed):
    conn = connect()
    conn.execute(
        "UPDATE tasks SET completed = ? WHERE id = ?",
        (completed, task_id)
    )
    conn.commit()
    conn.close()


def delete_task(task_id):
    conn = connect()
    conn.execute(
        "DELETE FROM tasks WHERE id = ?", (task_id,)
    )
    conn.commit()
    conn.close()


def get_task_statistics():
    conn = connect()
    total = conn.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    completed = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed = 1"
    ).fetchone()[0]

    conn.close()
    return total, completed, total - completed


# EXAMS

def add_exam(title, subject, exam_date, total_marks, obtained_marks):
    conn = connect()
    conn.execute("""
        INSERT INTO exams
        (title, subject, exam_date, total_marks, obtained_marks)
        VALUES (?, ?, ?, ?, ?)
    """, (title, subject, exam_date, total_marks, obtained_marks))
    conn.commit()
    conn.close()


def get_exams():
    conn = connect()
    data = conn.execute("""
        SELECT * FROM exams
        ORDER BY exam_date ASC, id ASC
    """).fetchall()
    conn.close()
    return data


def update_exam(exam_id, title, subject, exam_date,
                total_marks, obtained_marks):
    conn = connect()
    conn.execute("""
        UPDATE exams
        SET title = ?, subject = ?, exam_date = ?,
            total_marks = ?, obtained_marks = ?
        WHERE id = ?
    """, (
        title, subject, exam_date,
        total_marks, obtained_marks, exam_id
    ))
    conn.commit()
    conn.close()


def delete_exam(exam_id):
    conn = connect()
    conn.execute(
        "DELETE FROM exams WHERE id = ?", (exam_id,)
    )
    conn.commit()
    conn.close()


def get_exam_statistics():
    conn = connect()
    count, total, obtained = conn.execute("""
        SELECT COUNT(*),
               COALESCE(SUM(total_marks), 0),
               COALESCE(SUM(obtained_marks), 0)
        FROM exams
    """).fetchone()
    conn.close()

    average = round(obtained / total * 100, 2) if total else 0
    return count, total, obtained, average


def get_exam_subject_report():
    conn = connect()
    data = conn.execute("""
        SELECT subject, COUNT(*),
               COALESCE(SUM(total_marks), 0),
               COALESCE(SUM(obtained_marks), 0)
        FROM exams
        GROUP BY subject
        ORDER BY subject
    """).fetchall()
    conn.close()
    return data


# DASHBOARD STATISTICS

def get_statistics():
    conn = connect()

    subjects_count = conn.execute(
        "SELECT COUNT(*) FROM subjects"
    ).fetchone()[0]

    sessions_count = conn.execute(
        "SELECT COUNT(*) FROM schedule"
    ).fetchone()[0]

    sessions = conn.execute(
        "SELECT start_time, end_time FROM schedule"
    ).fetchall()

    total_minutes = 0

    for start, end in sessions:
        sh, sm = map(int, start.split(":"))
        eh, em = map(int, end.split(":"))
        total_minutes += (eh * 60 + em) - (sh * 60 + sm)

    conn.close()

    study_hours = round(total_minutes / 60, 1)
    return subjects_count, sessions_count, study_hours


# CREATE DATABASE TABLES
create_table()