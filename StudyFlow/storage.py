"""Small local SQLite storage layer for StudyFlow."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).parent / "studyflow.db"


@contextmanager
def connect(db_path: str | Path = DB_PATH):
    connection = sqlite3.connect(str(db_path), check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db(db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            pages INTEGER NOT NULL CHECK(pages BETWEEN 1 AND 500),
            difficulty INTEGER NOT NULL CHECK(difficulty BETWEEN 1 AND 5),
            familiarity INTEGER NOT NULL CHECK(familiarity BETWEEN 1 AND 5),
            complexity INTEGER NOT NULL CHECK(complexity BETWEEN 1 AND 5),
            exam_date TEXT,
            status TEXT NOT NULL DEFAULT 'Not started',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(subject_id, title)
        );
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
            session_date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            estimated_hours REAL NOT NULL,
            actual_hours REAL,
            pages INTEGER NOT NULL,
            difficulty INTEGER NOT NULL,
            familiarity INTEGER NOT NULL,
            complexity INTEGER NOT NULL,
            notes TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Planned',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)


def add_subject(name: str, db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("INSERT INTO subjects(name) VALUES (?)", (name.strip(),))


def get_subjects(db_path: str | Path = DB_PATH) -> list[dict[str, Any]]:
    with connect(db_path) as con:
        rows = con.execute("SELECT * FROM subjects ORDER BY name").fetchall()
    return [dict(row) for row in rows]


def add_topic(subject_id: int, title: str, pages: int, difficulty: int,
              familiarity: int, complexity: int, exam_date: str | None,
              db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("""INSERT INTO topics
            (subject_id, title, pages, difficulty, familiarity, complexity, exam_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (subject_id, title.strip(), pages, difficulty, familiarity, complexity, exam_date))


def get_topics(db_path: str | Path = DB_PATH) -> list[dict[str, Any]]:
    with connect(db_path) as con:
        rows = con.execute("""SELECT t.*, s.name AS subject_name
            FROM topics t JOIN subjects s ON s.id=t.subject_id
            ORDER BY CASE WHEN t.exam_date IS NULL THEN 1 ELSE 0 END, t.exam_date, s.name, t.title""").fetchall()
    return [dict(row) for row in rows]


def update_topic_status(topic_id: int, status: str, db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("UPDATE topics SET status=? WHERE id=?", (status, topic_id))


def add_session(topic: dict, session_date: str, start_time: str,
                estimated_hours: float, notes: str = "",
                db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("""INSERT INTO sessions
            (topic_id, session_date, start_time, estimated_hours, pages, difficulty,
             familiarity, complexity, notes, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Planned')""",
            (topic["id"], session_date, start_time, estimated_hours, topic["pages"],
             topic["difficulty"], topic["familiarity"], topic["complexity"], notes))


def get_sessions(db_path: str | Path = DB_PATH) -> list[dict[str, Any]]:
    with connect(db_path) as con:
        rows = con.execute("""SELECT se.*, t.title AS topic_title, s.name AS subject_name
            FROM sessions se JOIN topics t ON t.id=se.topic_id
            JOIN subjects s ON s.id=t.subject_id
            ORDER BY se.session_date, se.start_time, se.id""").fetchall()
    return [dict(row) for row in rows]


def complete_session(session_id: int, actual_hours: float, notes: str | None = None,
                     db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        if notes is None:
            con.execute("UPDATE sessions SET actual_hours=?, status='Completed' WHERE id=?",
                        (actual_hours, session_id))
        else:
            con.execute("UPDATE sessions SET actual_hours=?, notes=?, status='Completed' WHERE id=?",
                        (actual_hours, notes, session_id))
        topic_row = con.execute("SELECT topic_id FROM sessions WHERE id=?", (session_id,)).fetchone()
        if topic_row:
            con.execute("UPDATE topics SET status='In progress' WHERE id=? AND status='Not started'",
                        (topic_row["topic_id"],))


def delete_session(session_id: int, db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("DELETE FROM sessions WHERE id=? AND status='Planned'", (session_id,))


def delete_topic(topic_id: int, db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("DELETE FROM topics WHERE id=?", (topic_id,))


def mark_topic_completed(topic_id: int, db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("UPDATE topics SET status='Completed' WHERE id=?", (topic_id,))


def personal_training_records(db_path: str | Path = DB_PATH) -> list[dict[str, Any]]:
    with connect(db_path) as con:
        rows = con.execute("""SELECT pages, difficulty, familiarity, complexity,
            actual_hours AS actual_hours FROM sessions
            WHERE status='Completed' AND actual_hours IS NOT NULL""").fetchall()
    return [dict(row) for row in rows]


def reset_all(db_path: str | Path = DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("DELETE FROM sessions")
        con.execute("DELETE FROM topics")
        con.execute("DELETE FROM subjects")
