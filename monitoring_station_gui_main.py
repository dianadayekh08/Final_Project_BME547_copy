from flask import Flask, request, jsonify
import tkinter as tk
import base64
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from datetime import datetime
from monitoring_station_gui_second_window import SecondWindow

app = Flask(__name__)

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


def main_window():

    sec_win = None
    def exit_bttn_cmmd():
        root.destroy()

    def open_second():
        nonlocal sec_win

        if sec_win is not None and sec_win.win.winfo_exists():
            sec_win.win.destroy()

        patient_room = room_value.get()
        sec_win = SecondWindow(patient_room)


    def enable_room_number_enter_bttn(event):
        if room_value.get():
            room_enter_button.config(state="normal")

    root = tk.Tk()
    root.update()

    sec_win: SecondWindow

    label_room = ttk.Label(root, text="Select Room Number:")
    label_room.grid(column=2, row=2, sticky=tk.W, padx=5, pady=5)

    room_value = tk.IntVar()
    room_numbers = retrieve_occupied_rooms()

    if room_numbers is None:
        messagebox.showwarning("Response",
                               "None of the rooms are currently occupied.")

    combobox_room = ttk.Combobox(root, textvariable=room_value)
    combobox_room.bind("<<ComboboxSelected>>", enable_room_number_enter_bttn)
    combobox_room["values"] = room_numbers
    combobox_room["state"] = "readonly"
    combobox_room.grid(column=3, row=2, padx=5, pady=5)

    room_enter_button = ttk.Button(root, text="Enter",
                                   command=open_second,
                                   state="disabled"
                                   )
    room_enter_button.grid(row=2, column=4)

    exit_button = ttk.Button(root, text="Exit", command=exit_bttn_cmmd)
    exit_button.grid(column=4, row=1, padx=5, pady=5)

    root.mainloop()


if __name__ == "__main__":
    encoded_image_1 = encode_file_to_base64("test_file.png")
    encoded_image_2 = encode_file_to_base64("test_file2.png")

    patient_data = {
        "mrn": "123456",
        "patient_name": "Jane Doe",
        "room_number": "21",
        "cpap_pressure": 10,
        "cpap_records": [
            {
                "timestamp": "2026-04-07T10:30:00",
                "breathing_rate_bpm": 14,
                "apnea_count": 1,
                "flow_image": encoded_image_1
            },
            {
                "timestamp": "2026-04-07T11:15:00",
                "breathing_rate_bpm": 13,
                "apnea_count": 3,
                "flow_image": encoded_image_2
            }
        ]
    }
    result = collection.insert_one(patient_data)
    main_window()
