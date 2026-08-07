import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'degree_planner.db')

def load_db(path: str = DB_PATH):
    """Safely connects to the database and returns the core DataFrames."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Database tracking file not found at: {path}")
        
    with sqlite3.connect(path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        courses = pd.read_sql("SELECT * FROM Courses", conn)
        requirements = pd.read_sql("SELECT * FROM DegreeRequirements", conn)
        prereqs = pd.read_sql("SELECT * FROM Prerequisites", conn)
        history = pd.read_sql("SELECT * FROM StudentHistory", conn)
        
    return courses, requirements, prereqs, history

if __name__ == "__main__":
    try:
        c, r, p, h = load_db()
        print(f"Database Loaded Successfully:")
        print(f" - Courses: {len(c)}")
        print(f" - Degree Requirements: {len(r)}")
        print(f" - Prerequisites: {len(p)}")
        print(f" - Student History: {len(h)}")
    except Exception as e:
        print(f"Database load failed: {e}")
import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent.parent / "database" / "degree_planner.db"

def get_connection():
    return sqlite3.connect(str(DB_FILE))

def load_completed_from_db(student_id=1):
    """Return a set of completed course_ids for the student."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT course_id FROM StudentHistory WHERE student_id = ?", (student_id,))
        rows = cur.fetchall()
    return set(r[0] for r in rows)

def add_completed_to_db(course_ids, student_id=1):
    """Insert course completions (ignore duplicates)."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.executemany(
            "INSERT OR IGNORE INTO StudentHistory (student_id, course_id) VALUES (?, ?)",
            [(student_id, cid) for cid in course_ids]
        )
        conn.commit()

def remove_completed_from_db(course_ids, student_id=1):
    """Remove course completions."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.executemany(
            "DELETE FROM StudentHistory WHERE student_id = ? AND course_id = ?",
            [(student_id, cid) for cid in course_ids]
        )
        conn.commit()
def load_completed_from_db():
    """Placeholder: Returns a list or set of completed course IDs from the database."""
    return []

def add_completed_to_db(course_ids):
    """Placeholder: Adds a list of course IDs to the database."""
    pass

def remove_completed_from_db(course_ids):
    """Placeholder: Removes a list of course IDs from the database."""
    pass