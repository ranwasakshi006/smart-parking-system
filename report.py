import tkinter as tk
import sqlite3
from tkinter import ttk
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors

DB_PATH = "Database/parking.db"

def export_pdf():
    print("PDF Button Clicked")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT vehicle,
               number_plate,
               person,
               slot,
               status,
               date,
               time
        FROM parking_records
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    data = [
        ["Vehicle", "Plate", "Person", "Slot", "Status", "Date", "Time"]
    ]

    for row in rows:
        data.append(list(row))

    pdf = SimpleDocTemplate("Parking_Report.pdf")

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("BACKGROUND", (0,1), (-1,-1), colors.beige),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0,0), (-1,0), 10)
    ]))

    pdf.build([table])

    print("PDF Exported Successfully")

def open_report():

    report_window = tk.Toplevel()
    report_window.title("Parking Report")
    report_window.geometry("900x500")

    columns = (
        "Vehicle",
        "Number Plate",
        "Person",
        "Slot",
        "Status",
        "Date",
        "Time"
    )

    tree = ttk.Treeview(report_window, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=140)

    tree.pack(fill="both", expand=True)

    pdf_btn = tk.Button(
        report_window,
        text="Export PDF",
        font=("Arial",12,"bold"),
        bg="green",
        fg="white",
        command=export_pdf
    )

    pdf_btn.pack(pady=10)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT vehicle,
               number_plate,
               person,
               slot,
               status,
               date,
               time
        FROM parking_records
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    for row in rows:
        tree.insert("", tk.END, values=row)

    conn.close()
