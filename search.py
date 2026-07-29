import tkinter as tk
from tkinter import messagebox
import sqlite3

DB_PATH = "Database/parking.db"

def open_search():

    search_window = tk.Toplevel()
    search_window.title("Search Vehicle")
    search_window.geometry("600x450")
    search_window.configure(bg="#EAF4FC")

    tk.Label(
        search_window,
        text="Enter Number Plate",
        font=("Arial", 14, "bold"),
        bg="#EAF4FC"
    ).pack(pady=10)

    plate_entry = tk.Entry(search_window, font=("Arial", 14), width=25)
    plate_entry.pack(pady=5)

    result_label = tk.Label(
        search_window,
        text="",
        font=("Arial", 12),
        justify="left",
        bg="#EAF4FC"
    )
    result_label.pack(pady=20)

    def search_vehicle():

        plate = plate_entry.get().strip().upper()

        if plate == "":
            messagebox.showwarning("Warning", "Enter Number Plate")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
        SELECT vehicle, number_plate, person, slot, status, date, time, image_path
        FROM parking_records
        WHERE number_plate=?
        ORDER BY id DESC
        LIMIT 1
        """, (plate,))

        row = cursor.fetchone()
        conn.close()

        if row:
            result = f"""
Vehicle      : {row[0]}
Number Plate : {row[1]}
Person       : {row[2]}
Slot         : {row[3]}
Status       : {row[4]}
Date         : {row[5]}
Time         : {row[6]}
Image Path   : {row[7]}
"""
            result_label.config(text=result)
        else:
            result_label.config(text="No Record Found")

    tk.Button(
        search_window,
        text="🔍 Search",
        font=("Arial", 12, "bold"),
        bg="#4CAF50",
        fg="white",
        command=search_vehicle
    ).pack(pady=10)
