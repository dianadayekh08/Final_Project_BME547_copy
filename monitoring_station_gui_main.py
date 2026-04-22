from flask import Flask, request, jsonify
import tkinter as tk
import base64
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from datetime import datetime
from monitoring_station_gui_second_window import SecondWindow
from monitoring_station_helper_functions import (
    encode_file_to_base64,
    retrieve_occupied_rooms
)


def main_window():
    """ Creates and runs the main monitoring station GUI window

    This function initializes the main Tkinter window that allows the user to
    select a patient room from a dropdown menu. It retrieves occupied room
    numbers from the database and populates the selection box. The user can
    open a second window to view patient data or exit the application.

    The function also defines several subfunctions that handle button actions
    and UI interactions within the main window.

    """

    sec_win = None

    def exit_bttn_cmmd():
        """ Closes the main window when the exit button is clicked

        This subfunction is linked to the exit button. When triggered, it calls
        the destroy method on the root window, which closes the GUI and stops
        the Tkinter main event loop.

        """
        root.destroy()

    def open_second():
        """ Opens the second window for the selected patient room

        This subfunction is triggered when the "Enter" button is clicked. It
        retrieves the selected room number from the combobox and opens a new
        SecondWindow instance for that room.

        If a second window is already open, it is first destroyed to ensure
        that only one instance of the second window exists at a time.

        """
        nonlocal sec_win

        if sec_win is not None and sec_win.win.winfo_exists():
            sec_win.win.destroy()

        patient_room = room_value.get()
        sec_win = SecondWindow(patient_room)

    def enable_room_number_enter_bttn(event):
        """ Enables the enter button once a room is selected

        This subfunction is triggered when the user selects a value from the
        room number combobox. If a valid room number is selected, it enables
        the "Enter" button so the user can proceed to the second window.

        """
        if room_value.get():
            room_enter_button.config(state="normal")

    def refresh_rooms():
        """ Continuously updates the list of occupied room numbers to be
        displayed in the combobox

        This subfunction retrieves the current list of occupied room numbers
        from the database and updates the combobox values accordingly. If
        no rooms are occupied, the combobox is cleared.

        The function uses Tkinter's after method to schedule itself to run
        again after a fixed interval, ensuring that the room list
        stays up to date without blocking the main GUI event loop.

        """
        room_numbers = retrieve_occupied_rooms()

        if room_numbers:
            combobox_room["values"] = room_numbers
        else:
            combobox_room["values"] = []

        root.after(5000, refresh_rooms)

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

    refresh_rooms()
    root.mainloop()


if __name__ == "__main__":
    main_window()
