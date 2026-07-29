import time
import easyocr
from ultralytics import YOLO
import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import os
import re
from datetime import datetime
from search import open_search
from report import open_report

from database import (
    create_database,
    save_record,
    get_last_status,
    record_exit,
    get_dashboard_counts
)

reader = easyocr.Reader(['en'], gpu=False)

# ---------------- Login ---------------- #

def login():
    username = username_entry.get()
    password = password_entry.get()

    if username == "admin" and password == "1234":
        login_window.destroy()
        open_dashboard()
    else:
        messagebox.showerror("Login Failed", "Invalid Username or Password")


# ---------------- Dashboard ---------------- #

def open_dashboard():

    create_database()

    dashboard = tk.Tk()
    dashboard.title("ParkAI - Smart Parking System")
    dashboard.geometry("1000x650")
    dashboard.configure(bg="#EAF4FC")

    title = tk.Label(
        dashboard,
        text="🚗 ParkAI - Smart Parking System",
        font=("Arial",22,"bold"),
        bg="#0A4D68",
        fg="white",
        pady=15
    )
    title.pack(fill="x")

    camera_frame = tk.LabelFrame(
        dashboard,
        text="Live Camera",
        font=("Arial",14,"bold"),
        bg="white",
        width=700,
        height=400
    )

    camera_frame.place(x=20,y=80)

    camera_label = tk.Label(camera_frame,bg="black")
    camera_label.place(x=5,y=5,width=690,height=360)

    status_frame = tk.LabelFrame(
        dashboard,
        text="Parking Status",
        font=("Arial",14,"bold"),
        bg="white",
        width=240,
        height=400
    )

    status_frame.place(x=740,y=80)

    vehicle_label = tk.Label(
        status_frame,
        text="Vehicle : ---",
        bg="white",
        font=("Arial", 12)
    )
    vehicle_label.pack(pady=10)

    person_label = tk.Label(
        status_frame,
        text="Person : ---",
        bg="white",
        font=("Arial",12)
    )
    person_label.pack(pady=10)

    slot_label = tk.Label(
        status_frame,
        text="Slot : ---",
        bg="white",
        font=("Arial",12)
    )
    slot_label.pack(pady=10)
    
    plate_label = tk.Label(
        status_frame,
        text="Number Plate : ---",
        bg="white",
        font=("Arial",12)
    )
    plate_label.pack(pady=10)
    
    total_label = tk.Label(
        status_frame,
        text="Total Vehicles : 0",
        bg="white",
        fg="blue",
        font=("Arial", 12, "bold")
    )
    total_label.pack(pady=5)

    occupied_label = tk.Label(
        status_frame,
        text="Occupied Slots : 0",
        bg="white",
        fg="red",
        font=("Arial", 12, "bold")
    )
    occupied_label.pack(pady=5)

    available_label = tk.Label(
        status_frame,
        text="Available Slots : 20",
        bg="white",
        fg="green",
        font=("Arial", 12, "bold")
    )
    available_label.pack(pady=5)

    model = YOLO("yolov8n.pt")

    cap = None
    camera_running = False

    last_capture_time = 0
    capture_interval = 5   # 5 seconds
    last_plate = ""
    
    last_seen_time = 0
    last_vehicle = ""
    
    def update_frame():
        nonlocal cap, camera_running
        nonlocal last_capture_time, last_plate
        nonlocal last_seen_time, last_vehicle
        
        if not camera_running:
            return

        ret, frame = cap.read()

        if ret:
        # YOLO Detection
            results = model(frame, verbose=False)

            vehicle_name = "---"
            person_status = "No"
            slot_status = "Available"
            plate_number = "---"

            for result in results:
               for box in result.boxes:
                   cls = int(box.cls[0])
                   name = model.names[cls]

                   x1, y1, x2, y2 = map(int, box.xyxy[0])
                   if name == "person":
                      person_status = "Yes"

                   if name in ["car", "motorcycle", "bus", "truck"]:
                      vehicle_name = name.capitalize()
                      slot_status = "Occupied"

                      vehicle_crop = frame[y1:y2, x1:x2]

                      break

            vehicle_label.config(text=f"Vehicle : {vehicle_name}")
            person_label.config(text=f"Person : {person_status}")
            slot_label.config(text=f"Slot : {slot_status}")
           
            
            current_time = time.time()

            if vehicle_name != "---":
                last_seen_time = time.time()
                if current_time - last_capture_time >= capture_interval:

                    filename = time.strftime("%Y-%m-%d_%H-%M-%S") + ".jpg"
                    image_path = os.path.join("captures", filename)

                    cv2.imwrite(image_path, vehicle_crop)

                    last_capture_time = current_time

                    plate_text = "---"
                 
                    gray = cv2.cvtColor(vehicle_crop, cv2.COLOR_BGR2GRAY)

                    gray = cv2.resize(gray, None, fx=3, fy=3)

                    gray = cv2.GaussianBlur(gray, (3, 3), 0)

                    gray = cv2.equalizeHist(gray)

                    gray = cv2.threshold(
                        gray,
                        0,
                        255,
                        cv2.THRESH_BINARY + cv2.THRESH_OTSU
                    )[1]
                 
                    ocr_result = reader.readtext(
                        gray,
                        detail=0,
                        paragraph=False,
                        allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
                    )
                 
                    print("OCR Output:", ocr_result)


                    for text in ocr_result:
                     text = text.upper().replace(" ", "").replace("-", "")

                     text = text.replace("O", "0")
                     text = text.replace("I", "1")
                     text = text.replace("Q", "0")

                     if len(text) >=8:
                         plate_text = text
                         break

                    plate_label.config(text=f"Number Plate : {plate_text}")

                    if plate_text != "---" and len(plate_text) >= 8:

                        last_status = get_last_status(plate_text)

                        if last_status is None or last_status == "EXIT":

                            last_plate = plate_text


                            now = datetime.now()

                            save_record(
                                vehicle_name,
                                plate_text,
                                person_status,
                                slot_status,
                                "ENTRY",
                                now.strftime("%d-%m-%Y"),
                                now.strftime("%H:%M:%S"),
                                image_path
                            )
                            print("Image Saved :", filename)
        
            annotated_frame = results[0].plot()

            annotated_frame = cv2.resize(annotated_frame, (690, 360))
            annotated_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)

            img = Image.fromarray(annotated_frame)
            imgtk = ImageTk.PhotoImage(image=img)

            camera_label.imgtk = imgtk
            camera_label.configure(image=imgtk)

            # Dashboard Counters
            total, occupied, available = get_dashboard_counts()

            total_label.config(text=f"Total Vehicles : {total}")
            occupied_label.config(text=f"Occupied Slots : {occupied}")
            available_label.config(text=f"Available Slots : {available}")

            # Automatic EXIT Detection
            if vehicle_name == "---" and last_plate != "":

                if time.time() - last_seen_time > 5:

                    record_exit(
                        last_vehicle,
                        last_plate,
                        person_status,
                        "Available",
                        ""
                    )

                    print("EXIT Saved :", last_plate)

                    last_plate = ""
                    last_vehicle = ""

        camera_label.after(10, update_frame)
        
    
    def start_camera():
        nonlocal cap, camera_running

        if camera_running:
            return

        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            messagebox.showerror("Camera Error", "Webcam not found!")
            return

        camera_running = True
        update_frame()


    def stop_camera():
        nonlocal cap, camera_running

        camera_running = False

        if cap is not None:
            cap.release()
            cap = None

        camera_label.configure(image="")

    def capture_image():
        nonlocal cap

        if cap is None:
            messagebox.showwarning("Warning", "Please start the camera first!")
            return

        ret, frame = cap.read()

        if ret:
            if not os.path.exists("captures"):
                os.makedirs("captures")

            filename = "captures/capture.jpg"
            cv2.imwrite(filename, frame)
            messagebox.showinfo("Success", f"Image saved:\n{filename}")


    tk.Button(
       dashboard,
       text="▶ Start Camera",
       width=15,
       bg="green",
       fg="white",
       command=start_camera
    ).place(x=20, y=530)

    tk.Button(
       dashboard,
       text="📸 Capture",
       width=15,
       bg="orange",
       command=capture_image
    ).place(x=180, y=530)

    tk.Button(
       dashboard,
       text="🔍 Search",
       width=15,
       bg="deepskyblue",
       fg="white",
       command=open_search
    ).place(x=340, y=530)

    tk.Button(
       dashboard,
       text="📊 Report",
       width=15,
       bg="purple",
       fg="white",
       command=open_report
    ).place(x=500, y=530)

    tk.Button(
       dashboard,
       text="⏹ Stop Camera",
       width=15,
       bg="red",
       fg="white",
       command=stop_camera
    ).place(x=660, y=530)

    tk.Button(
       dashboard,
       text="❌ Exit",
       width=15,
       command=dashboard.destroy
    ).place(x=820, y=530)

    dashboard.mainloop()

# ---------------- Login Window ---------------- #

login_window = tk.Tk()
login_window.title("ParkAI Login")
login_window.geometry("450x350")
login_window.configure(bg="#EAF4FC")

tk.Label(
    login_window,
    text="🚗 ParkAI",
    font=("Arial",22,"bold"),
    bg="#EAF4FC",
    fg="#0A4D68"
).pack(pady=20)

tk.Label(login_window, text="Username", bg="#EAF4FC").pack()

username_entry = tk.Entry(login_window, width=30)
username_entry.pack()

tk.Label(login_window, text="Password", bg="#EAF4FC").pack(pady=10)

password_entry = tk.Entry(login_window, width=30, show="*")
password_entry.pack()

tk.Button(
    login_window,
    text="Login",
    width=18,
    bg="#0A4D68",
    fg="white",
    command=login
).pack(pady=20)

login_window.mainloop()
