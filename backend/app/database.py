import sqlite3
from pathlib import Path
from .config import DATABASE_PATH

def connect():
    p = Path(DATABASE_PATH)
    if str(p.parent) not in ('.', ''): p.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(p)); db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT, description TEXT NOT NULL, location TEXT NOT NULL,
        reporter_name TEXT, category TEXT NOT NULL, urgency TEXT NOT NULL, severity_score INTEGER NOT NULL,
        recommended_department TEXT NOT NULL, summary TEXT NOT NULL, reasoning TEXT NOT NULL,
        missing_information TEXT NOT NULL, suggested_next_steps TEXT NOT NULL, safety_note TEXT NOT NULL,
        analysis_mode TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Needs review', created_at TEXT NOT NULL)''')
        db.commit()
