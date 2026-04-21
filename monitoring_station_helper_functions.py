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

def encode_file_to_base64(filepath):
    with open(filepath, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def retrieve_occupied_rooms():
    room_numbers = []
    entries = collection.find()
    for entry in entries:
        try:
            if int(entry["room_number"]) not in room_numbers:
                room_numbers += [int(entry["room_number"])]
        except KeyError:
            pass

    if len(room_numbers) == 0:
        return None
    else:
        print(room_numbers)
        return room_numbers


def retrieve_patient_data(patient_room):
    patient_data = collection.find_one({"room_number": str(patient_room)})
    return patient_data


def retrieve_picture_string_given_time(room_number, time):
    result = collection.find_one(
        {"room_number": str(room_number), "cpap_records.timestamp": str(time)},
        {"cpap_records.$": 1, "_id": 0}
        )
    return result


def convert_datestring_to_iso_string(date_str):
    dt = datetime.strptime(date_str, "%B %d, %Y at %I:%M:%S %p")
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def convert_iso_string_to_datestring(iso_str):
    dt = datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%S")
    day = dt.day
    return dt.strftime(f"%B {day}, %Y at %I:%M:%S %p")


def retrieve_data_entry_times(patient_room):
    patient_data = retrieve_patient_data(patient_room)
    try:
        cpap_data = patient_data["cpap_records"]
        times = []
        for entry in cpap_data:
            try:
                time_recorded = entry["timestamp"]
                time_formatted = convert_iso_string_to_datestring(
                    time_recorded
                    )
                times += [time_formatted]
            except KeyError:
                pass
        if len(times) == 0:
            return None
        else:
            return times
    except KeyError:
        return None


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
