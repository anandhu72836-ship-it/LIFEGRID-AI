import sqlite3
from pathlib import Path

def get_db(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db

def init_db(path):
    db = get_db(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS emergencies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT, phone TEXT, emergency_type TEXT, description TEXT,
        location TEXT, latitude REAL DEFAULT 0, longitude REAL DEFAULT 0,
        priority TEXT, risk_score INTEGER, warning TEXT, recommendation TEXT,
        status TEXT DEFAULT 'Reported', created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS hospitals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, area TEXT, specialties TEXT, demo_status TEXT, phone TEXT
    );
    CREATE TABLE IF NOT EXISTS ambulances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        unit_code TEXT, area TEXT, type TEXT, status TEXT
    );
    """)
    db.commit()
    db.close()

def seed_demo_data(path):
    db = get_db(path)
    if db.execute("SELECT COUNT(*) FROM hospitals").fetchone()[0] == 0:
        db.executemany("INSERT INTO hospitals (name, area, specialties, demo_status, phone) VALUES (?, ?, ?, ?, ?)", [
            ("LIFEGRID Demo Medical Centre", "Central Zone", "Emergency, General Medicine", "Demo listing", "000-000-0000"),
            ("Northside Community Hospital", "North Zone", "Trauma, General Medicine", "Demo listing", "000-000-0000"),
            ("Coastal Care Hospital", "South Zone", "Emergency, Cardiology", "Demo listing", "000-000-0000")
        ])
    if db.execute("SELECT COUNT(*) FROM ambulances").fetchone()[0] == 0:
        db.executemany("INSERT INTO ambulances (unit_code, area, type, status) VALUES (?, ?, ?, ?)", [
            ("DEMO-AMB-01", "Central Zone", "Basic Life Support (demo)", "Available"),
            ("DEMO-AMB-02", "North Zone", "Advanced Life Support (demo)", "Available"),
            ("DEMO-AMB-03", "South Zone", "Basic Life Support (demo)", "On assignment (demo)")
        ])
    db.commit()
    db.close()
