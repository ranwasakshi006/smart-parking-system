import os
import sqlite3

DB_PATH = "Database/parking.db"

def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS parking_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle TEXT,
        number_plate TEXT,
        person TEXT,
        slot TEXT,
        status TEXT,
        date TEXT,
        time TEXT,
        image_path TEXT
    )
    """)

    conn.commit()
    conn.close()

    print("Database Created Successfully")


def save_record(vehicle, plate, person, slot, status, date, time, image_path):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO parking_records
    (vehicle, number_plate, person, slot, status, date, time, image_path)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (vehicle, plate, person, slot, status, date, time, image_path))

    conn.commit()
    conn.close()

def get_last_status(plate):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT status
        FROM parking_records
        WHERE number_plate=?
        ORDER BY id DESC
        LIMIT 1
    """, (plate,))

    row = cursor.fetchone()
    conn.close()

    if row:
        return row[0]
    return None    


def record_exit(vehicle, plate, person, slot, image_path):
    from datetime import datetime

    save_record(
        vehicle,
        plate,
        person,
        slot,
        "EXIT",
        datetime.now().strftime("%d-%m-%Y"),
        datetime.now().strftime("%H:%M:%S"),
        image_path
    )
    

def get_dashboard_counts():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM parking_records")
    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM parking_records
        WHERE status='ENTRY'
    """)
    occupied = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM parking_records
        WHERE status='EXIT'
    """)
    exited = cursor.fetchone()[0]

    conn.close()

    available = max(0, 20 - occupied)

    return total, occupied, available
