import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from datetime import datetime
import base64
import io
from PIL import Image, ImageTk
from tkinter import filedialog
import requests

BASE_URL = "http://127.0.0.1:5000"


def encode_file_to_base64(filepath):
    """ Encodes a file into a base64 string

    This function reads a file in binary mode and converts its contents
    into a base64-encoded string. The encoded string can be used for
    storage or transmission.

    Returns:
        str: Base64-encoded representation of the file.
    
    """
    with open(filepath, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def retrieve_occupied_rooms():
    """ Retrieves a list of occupied room numbers from the API

    This function sends a GET request to the backend API to obtain all
    currently occupied room numbers.

    Returns:
        list: A list of occupied room numbers.
    
    """
    return requests.get(f"{BASE_URL}/monitoring_station/rooms").json()


def retrieve_patient_data(room):
    """ Retrieves patient data for a given room

    This function sends a GET request to the API to obtain patient
    information associated with the specified room number.

    Returns:
        dict: Patient data including demographics and CPAP records.
    
    """
    url = f"{BASE_URL}/monitoring_station/room/{room}/patient"
    return requests.get(url).json()


def retrieve_picture_string_given_time(room, time):
    """ Retrieves a CPAP record for a given room and timestamp

    This function sends a GET request to the API to obtain a specific
    CPAP record, including the base64-encoded flow image, for the
    specified room and timestamp.

    Returns:
        dict: CPAP record containing image and associated data.
    
    """
    url = f"{BASE_URL}/monitoring_station/room/{room}/image/{time}"
    return requests.get(url).json()


def convert_datestring_to_iso_string(date_str):
    """ Converts a formatted date string to ISO format

    This function takes a human-readable date string and converts it
    into ISO format (YYYY-MM-DDTHH:MM:SS) for consistent storage and
    API usage.

    Returns:
        str: ISO-formatted timestamp.
    
    """
    dt = datetime.strptime(date_str, "%B %d, %Y at %I:%M:%S %p")
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def convert_iso_string_to_datestring(iso_str):
    """ Converts an ISO timestamp to a human-readable string

    This function takes an ISO-formatted timestamp and converts it
    into a more readable format for display in the GUI.

    Returns:
        str: Formatted date string for user display.
    
    """
    dt = datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%S")
    day = dt.day
    return dt.strftime(f"%B {day}, %Y at %I:%M:%S %p")


def retrieve_data_entry_times(patient_room):
    times = requests.get(
        f"{BASE_URL}/monitoring_station/room/{patient_room}/times"
        ).json()
    formatted_times = []
    if len(times) == 0:
        return None
    else:
        for time in times:
            formatted_times += [convert_iso_string_to_datestring(
                time
            )]
        return formatted_times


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


def acceptable_apnea_count(apnea_events):
    if apnea_events >= 2:
        return False
    if apnea_events < 2:
        return True


def is_valid_pressure(value):
    try:
        value = float(value)
        return 4 <= value <= 25
    except ValueError:
        return False
