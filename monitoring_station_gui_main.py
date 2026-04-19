from flask import Flask, request, jsonify
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from monitoring_station_gui_second_window import SecondWindow

app = Flask(__name__)

uri = "mongodb+srv://dianadayekh08_db_user:UkfQ13E8EKMIKq4k@clusterbme574.ef8ljzx.mongodb.net/?appName=ClusterBME574"

client = MongoClient(uri)
client.admin.command('ping')

db = client["547FinalProject"]
collection = db["patients"]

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

    def exit_bttn_cmmd():
        root.destroy()    

    def open_second():
        nonlocal sec_win
        sec_win = SecondWindow()
    
    def enable_room_number_enter_bttn(event):
        if room_value.get():
            room_enter_button.config(state="normal")
                
    root = tk.Tk()
    root.update()

    sec_win: SecondWindow

    base_font = ("arial", 18)
    
    label_room = tk.Label(root, text="Select Room Number:", font=base_font)
    label_room.grid(column=2, row=2, sticky=tk.W, padx=5, pady=5)

    room_value = tk.StringVar()
    room_numbers = retrieve_occupied_rooms()

    if room_numbers == None:
        messagebox.showwarning("Response", "None of the rooms are currently \
                               occupied. Please try again later.")

    combobox_room = ttk.Combobox(root, font=base_font, textvariable=room_value)
    combobox_room.bind("<<ComboboxSelected>>", enable_room_number_enter_bttn)
    combobox_room["values"] = room_numbers
    combobox_room["state"] = "readonly"

    combobox_room.grid(column=3, row=2, padx=5, pady=5)

    room_enter_button = tk.Button(root, text="Enter",
                            command=open_second,
                            state="disabled")  # start disabled
    room_enter_button.grid(row=2, column=4)

    exit_button = tk.Button(root, text="Exit",
                            font=base_font,
                            padx=2, pady=2,
                            command=exit_bttn_cmmd
                            )
    exit_button.grid(column=4, row=1,
                     padx=5, pady=5)
        
    root.mainloop()

if __name__ == "__main__":
    #entry = {
    #    "name": "Ella Alan",
    #    "room_number": "12"
    #}
    #collection.insert_one(entry)
    #retrieve_occupied_rooms()
    main_window()

