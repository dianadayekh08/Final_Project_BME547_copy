import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from datetime import datetime
import base64
import io
from PIL import Image, ImageTk
from tkinter import filedialog

uri_first_half = "mongodb+srv://dianadayekh08_db_user:UkfQ13E8EKMIKq4k"
uri_second_half = "@clusterbme574.ef8ljzx.mongodb.net/?appName=ClusterBME574"
uri = uri_first_half + uri_second_half

client = MongoClient(uri)
client.admin.command('ping')

db = client["547FinalProject"]
collection = db["patients"]


def retrieve_picture_string_given_time(room_number, time):
    result = collection.find_one(
        {"mrn": "123456", "cpap_records.timestamp": "2026-04-07T11:15:00"},
        {"cpap_records.$": 1,"_id": 0}
        )
    return result

def load_from_base64(b64_string):
    image_bytes = base64.b64decode(b64_string)
    image = Image.open(io.BytesIO(image_bytes))
    return ImageTk.PhotoImage(image)


def resize_keep_aspect_pil(img, max_width):
    scale = max_width / img.width
    new_size = (int(img.width * scale), int(img.height * scale))
    return img.resize(new_size, Image.Resampling.LANCZOS)


def load_resized_from_base64(b64_string, root):
    image_bytes = base64.b64decode(b64_string)
    img = Image.open(io.BytesIO(image_bytes))
    max_width = root.winfo_screenwidth() // 3
    img = resize_keep_aspect_pil(img, max_width)
    return ImageTk.PhotoImage(img)

def convert_iso_string_to_datestring(iso_str):
    dt = datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%S")
    day = dt.day
    return dt.strftime(f"%B {day}, %Y at %I:%M:%S %p")

class ThirdWindow:

    def __init__(self, room_number, time1, time2):
        self.win = tk.Toplevel()
        self.win.title("Third Window")

        result1 = retrieve_picture_string_given_time(room_number, time1)
        result2 = retrieve_picture_string_given_time(room_number, time2)

        b64_img1 = result1["cpap_records"][0]["flow_image"]
        b64_img2 = result2["cpap_records"][0]["flow_image"]

        self.img1 = load_resized_from_base64(b64_img1, self.win)
        self.img2 = load_resized_from_base64(b64_img2, self.win)

        img1_label = "Graph from " + convert_iso_string_to_datestring(time1)
        img2_label = "Graph from " + convert_iso_string_to_datestring(time2)
        ttk.Label(self.win, text=img1_label
                  ).grid(row=0, column=0, padx=10, pady=5)
        ttk.Label(self.win, text=img2_label
                  ).grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(self.win, image=self.img1).grid(row=1, column=0, padx=10, pady=10)
        ttk.Label(self.win, image=self.img2).grid(row=1, column=1, padx=10, pady=10)

        ttk.Button(
            self.win,
            text=f"Download graph from {convert_iso_string_to_datestring(time1)}",
            command=lambda: self.download_image(b64_img1, time1)
        ).grid(row=2, column=0, padx=10, pady=5)

        ttk.Button(
            self.win,
            text=f"Download graph from {convert_iso_string_to_datestring(time2)}",
            command=lambda: self.download_image(b64_img2, time2)
        ).grid(row=2, column=1, padx=10, pady=5)

        ttk.Button(self.win, text="Close",
                   command=self.close_cmd).grid(row=3, column=0, columnspan=2, pady=10)
        
    def download_image(self, b64_string, timestamp):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            initialfile=f"graph_{timestamp.replace(':','-')}.png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )

        if not file_path:
            return

        image_bytes = base64.b64decode(b64_string)
        with open(file_path, "wb") as f:
            f.write(image_bytes)        

    def close_cmd(self):
        self.win.destroy()