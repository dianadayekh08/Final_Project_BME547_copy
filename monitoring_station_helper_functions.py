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
    """Encode a file into a base64 string

    This function reads a file in binary mode and converts its contents
    into a base64-encoded string. This is commonly used for transmitting
    image data through APIs.

    Args:
        filepath (str): path to the file to be encoded

    Returns:
        str: base64-encoded representation of the file
    """
    with open(filepath, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def retrieve_occupied_rooms():
    """Retrieve a list of occupied room numbers from the API

    This function sends a GET request to the backend API to obtain
    all currently occupied room numbers.

    Args:
        None

    Returns:
        list: list of occupied room numbers
    """
    return requests.get(f"{BASE_URL}/monitoring_station/rooms").json()


def retrieve_patient_data(room):
    """Retrieve patient data for a given room

    This function sends a GET request to the API to obtain patient
    information associated with the specified room number.

    Args:
        room (int or str): room number of the patient

    Returns:
        dict: patient data including demographics and CPAP records
    """
    url = f"{BASE_URL}/monitoring_station/room/{room}/patient"
    return requests.get(url).json()


def retrieve_picture_string_given_time(room, time):
    """Retrieve a CPAP record for a given room and timestamp

    This function sends a GET request to the API to obtain a specific
    CPAP record, including the base64-encoded flow image, for the
    specified room and timestamp.

    Args:
        room (int or str): room number of the patient
        time (str): timestamp in ISO format

    Returns:
        dict: CPAP record containing image and associated data
    """
    url = f"{BASE_URL}/monitoring_station/room/{room}/image/{time}"
    return requests.get(url).json()


from datetime import datetime


def convert_datestring_to_iso_string(date_str):
    """Convert a formatted date string to ISO format

    This function converts a human-readable date string into ISO format
    (YYYY-MM-DDTHH:MM:SS.ssssss) for consistent storage and API usage.

    Args:
        date_str (str): formatted date string

    Returns:
        str: ISO-formatted timestamp
    """
    dt = datetime.strptime(date_str, "%B %d, %Y at %I:%M:%S.%f %p")
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")


def convert_iso_string_to_datestring(iso_str):
    """ Converts an ISO timestamp to a human-readable string

    This function takes an ISO-formatted timestamp and converts it
    into a more readable format for display in the GUI.

    Returns:
        str: Formatted date string for user display.
    """
    dt = datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%S.%f")
    day = dt.day
    return dt.strftime(f"%B {day}, %Y at %I:%M:%S.%f %p")


def retrieve_data_entry_times(patient_room):
    """Retrieve and format CPAP record timestamps for a patient

    This function sends a GET request to the API to retrieve all
    timestamps associated with a patient's CPAP records. Each timestamp
    is then converted into a human-readable format.

    Args:
        patient_room (int or str): room number of the patient

    Returns:
        list or None: list of formatted timestamps, or None if no data exists
    """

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
    """Convert a base64 string into a Tkinter-compatible image

    This function decodes a base64-encoded image string and converts it
    into a PhotoImage object that can be displayed in a Tkinter GUI.

    Args:
        b64_string (str): base64-encoded image string

    Returns:
        ImageTk.PhotoImage: image object for GUI display
    """
    image_bytes = base64.b64decode(b64_string)
    image = Image.open(io.BytesIO(image_bytes))
    return ImageTk.PhotoImage(image)


def resize_keep_aspect_pil(img, max_width):
    """Resize an image while maintaining aspect ratio

    This function scales a PIL image to a specified maximum width while
    preserving its original aspect ratio.

    Args:
        img (PIL.Image): image to be resized
        max_width (int): maximum allowed width

    Returns:
        PIL.Image: resized image
    """
    scale = max_width / img.width
    new_size = (int(img.width * scale), int(img.height * scale))
    return img.resize(new_size, Image.Resampling.LANCZOS)


def load_resized_from_base64(b64_string, root):
    """Load and resize a base64 image for display

    This function decodes a base64 image string, resizes it based on
    the screen width, and converts it into a Tkinter-compatible image.

    Args:
        b64_string (str): base64-encoded image string
        root (tk.Tk or tk.Toplevel): root window used for sizing reference

    Returns:
        ImageTk.PhotoImage: resized image for GUI display
    """
    image_bytes = base64.b64decode(b64_string)
    img = Image.open(io.BytesIO(image_bytes))
    max_width = root.winfo_screenwidth() // 3
    img = resize_keep_aspect_pil(img, max_width)
    return ImageTk.PhotoImage(img)


def acceptable_apnea_count(apnea_events):
    """Determine if apnea event count is within acceptable limits

    This function evaluates whether the number of apnea events is below
    the threshold of concern (less than 2 events).

    Args:
        apnea_events (int): number of apnea events recorded

    Returns:
        bool: True if acceptable, False otherwise
    """
    if apnea_events >= 2:
        return False
    if apnea_events < 2:
        return True


def is_valid_pressure(value):
    """Validate a CPAP pressure value

    This function checks whether the provided value is numeric and within
    the acceptable CPAP pressure range (4 to 25 cmH2O).

    Args:
        value (str or float): pressure value to validate

    Returns:
        bool: True if the value is valid, False otherwise
    """
    try:
        value = float(value)
        return 4 <= value <= 25
    except ValueError:
        return False
