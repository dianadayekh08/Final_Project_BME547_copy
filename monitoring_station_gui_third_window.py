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

class ThirdWindow:

    def __init__(self, room_number, time1, time2):
        self.win = tk.Toplevel()
        self.win.title("Third Window")

        ttk.Label(self.win, text="This is Window 3").grid(row=0, column=0)

        ttk.Button(self.win, text="Close",
                   command=self.close_cmd).grid(row=1, column=0)
        
        print(retrieve_picture_string_given_time(room_number, time1))

    def close_cmd(self):
        self.win.destroy()