import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from datetime import datetime
import base64
import io
from PIL import Image, ImageTk
from tkinter import filedialog
from monitoring_station_helper_functions import (
    retrieve_picture_string_given_time,
    convert_iso_string_to_datestring,
    load_resized_from_base64
)


class ThirdWindow:
    """ Creates and manages the third window for graph comparison

    This class initializes a Tkinter Toplevel window that displays two
    CPAP flow graphs side-by-side for comparison. The graphs correspond
    to two different timestamps for the same patient room.

    The window also provides options to download each graph and close
    the comparison view.
    
    """

    def __init__(self, room_number, time1, time2):
        """ Initializes the third window with two graphs to compare

        This constructor retrieves two CPAP flow images for the specified
        room and timestamps. The images are decoded, resized, and displayed
        side-by-side in the window with corresponding timestamp labels.

        It also creates buttons that allow the user to download each image
        and close the window.
        
        """
        self.win = tk.Toplevel()
        self.win.title("Third Window")

        result1 = retrieve_picture_string_given_time(room_number, time1)
        result2 = retrieve_picture_string_given_time(room_number, time2)

        b64_img1 = result1["flow_image"]
        b64_img2 = result2["flow_image"]

        self.img1 = load_resized_from_base64(b64_img1, self.win)
        self.img2 = load_resized_from_base64(b64_img2, self.win)

        img1_label = "Graph from " + convert_iso_string_to_datestring(time1)
        img2_label = "Graph from " + convert_iso_string_to_datestring(time2)
        ttk.Label(self.win, text=img1_label
                  ).grid(row=0, column=0, padx=10, pady=5)
        ttk.Label(self.win, text=img2_label
                  ).grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(self.win, image=self.img1
                  ).grid(row=1, column=0, padx=10, pady=10)
        ttk.Label(self.win, image=self.img2
                  ).grid(row=1, column=1, padx=10, pady=10)

        formatted_time1 = convert_iso_string_to_datestring(time1)
        ttk.Button(
            self.win,
            text=f"Download graph from {formatted_time1}",
            command=lambda: self.download_image(b64_img1, time1)
        ).grid(row=2, column=0, padx=10, pady=5)

        formatted_time2 = convert_iso_string_to_datestring(time2)
        ttk.Button(
            self.win,
            text=f"Download graph from {formatted_time2}",
            command=lambda: self.download_image(b64_img2, time2)
        ).grid(row=2, column=1, padx=10, pady=5)

        ttk.Button(self.win, text="Close",
                   command=self.close_cmd
                   ).grid(row=3, column=0, columnspan=2, pady=10)

    def download_image(self, b64_string, timestamp):
        """ Saves a base64-encoded graph image to a file

        This function opens a file dialog to allow the user to select a
        save location and filename. The provided base64 string is decoded
        into image bytes and written to a PNG file. The default filename
        includes the timestamp of the graph.

        If the user cancels the file dialog, no file is saved.
        
        """
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            initialfile=f"graph_{timestamp.replace(':', '-')}.png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )

        if not file_path:
            return

        image_bytes = base64.b64decode(b64_string)
        with open(file_path, "wb") as f:
            f.write(image_bytes)

    def close_cmd(self):
        """ Closes the third window when the close button is clicked

        This function is linked to the "Close" button. When triggered, it
        destroys the current window and exits the comparison view.
        
        """
        self.win.destroy()
