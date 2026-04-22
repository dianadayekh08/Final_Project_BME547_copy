import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from datetime import datetime
import base64
import requests
from PIL import Image, ImageTk
from tkinter import filedialog
from monitoring_station_gui_third_window import ThirdWindow
from monitoring_station_helper_functions import (
    retrieve_patient_data,
    convert_datestring_to_iso_string,
    convert_iso_string_to_datestring,
    retrieve_data_entry_times,
    load_resized_from_base64,
    acceptable_apnea_count,
    is_valid_pressure
)

BASE_URL = "http://67.159.77.97:5000"


class SecondWindow:
    """ Creates and manages the second window displaying patient data

    This class initializes a Tkinter Toplevel window that displays detailed
    information for a selected patient room. It retrieves patient data from
    the backend API, displays CPAP metrics, and allows the user to interact
    with the data through features such as updating pressure, saving images,
    and comparing graphs.

    The window also provides navigation controls and validation for user input.

    """

    def __init__(self, patient_room):
        """ Initializes the second window with patient-specific data

        This constructor creates a new window displaying patient information
        such as MRN, name, CPAP pressure, breathing rate, apnea events, and
        the latest recorded graph. It retrieves the relevant data using helper
        functions and dynamically populates the GUI elements.

        It also sets up buttons for saving images, comparing graphs, updating
        CPAP pressure, and returning to the main window.

        """
        self.win = tk.Toplevel()
        self.win.title("Second Window")

        self.patient_room = patient_room

        room_label = "Room: "
        ttk.Label(self.win,
                  text=room_label
                  ).grid(row=2, column=1)
        ttk.Label(self.win,
                  text=str(patient_room)
                  ).grid(row=2, column=2)

        patient_data = retrieve_patient_data(patient_room)

        patient_mrn = patient_data["patient_mrn"]
        ttk.Label(self.win,
                  text="Patient MRN: "
                  ).grid(row=3, column=1)
        ttk.Label(self.win,
                  text=str(patient_mrn)
                  ).grid(row=3, column=2)

        try:
            name = patient_data["patient_name"]
            ttk.Label(self.win,
                      text="Patient Name: "
                      ).grid(row=4, column=1)
            ttk.Label(self.win,
                      text=name).grid(row=4, column=2)
        except KeyError:
            ttk.Label(self.win,
                      text="Patient Name: "
                      ).grid(row=4, column=1)

        try:
            latest_cpap_record = patient_data["cpap_data"][-1]
            latest_cpap_pressure = latest_cpap_record["cpap_pressure"]
            ttk.Label(self.win,
                      text="Latest recorded CPAP pressure: "
                      ).grid(row=5, column=1)
            self.cpap_value_label = ttk.Label(
                self.win,
                text=str(latest_cpap_pressure) + " cmH2O"
                )
            self.cpap_value_label.grid(row=5, column=2)
        except KeyError:
            ttk.Label(self.win,
                      text="Latest recorded CPAP pressure: "
                      ).grid(row=5, column=1)
            self.cpap_value_label = ttk.Label(self.win,
                                              text=" " + " cmH2O"
                                              )
            self.cpap_value_label.grid(row=5, column=2)

        try:
            breathing_rate = latest_cpap_record["breathing_rate_bpm"]
            ttk.Label(self.win, text="Breathing rate: "
                      ).grid(row=6, column=1)
            breathing_text = str(breathing_rate) + " bpm"
            self.breathing_rate_label = ttk.Label(self.win,
                                                  text=breathing_text
                                                  )
            self.breathing_rate_label.grid(row=6, column=2)
        except KeyError:
            pass

        try:
            apnea_count = latest_cpap_record["apnea_count"]

            if acceptable_apnea_count(apnea_count) is False:
                ttk.Label(self.win, text="Apnea Events: "
                          ).grid(row=7, column=1)
                style = ttk.Style()
                style.configure("Red.TLabel", foreground="red")
                self.apnea_label = ttk.Label(self.win,
                                             text=str(apnea_count),
                                             style="Red.TLabel"
                                             )
                self.apnea_label.grid(row=7, column=2)
            else:
                ttk.Label(self.win, text="Apnea Events: "
                          ).grid(row=7, column=1)
                self.apnea_label = ttk.Label(self.win,
                                             text=str(apnea_count))
                self.apnea_label.grid(row=7, column=2)
        except KeyError:
            pass

        try:
            time_recorded = latest_cpap_record["timestamp"]
            time_formatted = convert_iso_string_to_datestring(time_recorded)
            self.time_label = ttk.Label(self.win,
                                        text="Data as of " + time_formatted
                                        )
            self.time_label.grid(row=8, column=1, columnspan=2)

        except KeyError:
            pass

        try:
            graph = load_resized_from_base64(
                latest_cpap_record["flow_plot_image"],
                self.win
            )

            self.graph_label = ttk.Label(self.win, image=graph)
            self.graph_label.image = graph
            self.graph_label.grid(row=2, column=3, rowspan=6, columnspan=2)

            save_button = ttk.Button(
                self.win,
                text="Save Image",
                command=lambda: self.download_image(
                    latest_cpap_record["flow_plot_image"]
                    )
            )

            save_button.grid(row=9, column=3)
            compare_button = ttk.Button(
                self.win,
                text="Compare with another graph",
                command=self.open_compare_popup
            )
            compare_button.grid(row=9, column=4)

        except KeyError:
            pass

        change_room_bttn = ttk.Button(self.win,
                                      text="Choose a different room",
                                      command=self.close_cmd)
        change_room_bttn.grid(row=1, column=1)

        update_button = ttk.Button(self.win,
                                   text="Update CPAP Pressure",
                                   command=self.update_cpap_pressure)
        update_button.grid(row=9, column=1, columnspan=2)
        self.start_auto_refresh()

    def close_cmd(self):
        """ Closes the second window when the user selects a different room

        This function is linked to the "Choose a different room" button.
        When triggered, it destroys the current window, allowing the user
        to return to the main window and select another patient room.

        """
        self.win.destroy()

    def open_compare_popup(self):
        """ Opens a popup window for selecting a graph to compare

        This function creates a new popup window that allows the user to
        select a previous timestamped graph for comparison with the most
        recent graph. The user can optionally download the selected graph
        before comparison.

        Once a selection is made, the function opens the third window to
        display both graphs side-by-side.

        """

        popup = tk.Toplevel(self.win)
        popup.title("Compare Graphs")
        popup.geometry("300x150")

        ttk.Label(popup, text="Select a graph to compare:").pack(pady=10)
        room = self.patient_room
        options = retrieve_data_entry_times(room)

        selected = tk.StringVar()

        dropdown = ttk.Combobox(
            popup,
            textvariable=selected,
            values=options,
            state="readonly"
        )
        dropdown.pack(pady=5)

        def refresh_dropdown():
            options = retrieve_data_entry_times(room)
            dropdown["values"] = options

            popup.after(10000, refresh_dropdown)

        download_var = tk.BooleanVar(master=popup,
                                     value=False)

        download_check = ttk.Checkbutton(
            popup,
            text="Download?",
            variable=download_var,
            onvalue=True,
            offvalue=False
            )

        download_check.pack(pady=5)

        def compare_action():
            """ Handles graph comparison and optional download action

            This subfunction is triggered when the "Compare" button is clicked
            in the popup window. It retrieves the user-selected timestamp and,
            if requested, allows the user to save the corresponding graph image
            to a file.

            It then identifies the most recent CPAP record for the current
            patient, converts the selected timestamp into ISO format, and
            opens the third window to display both graphs side-by-side for
            comparison. The popup window is closed after the action completes.

            """
            chosen = selected.get()

            if download_var.get():
                file_path = filedialog.asksaveasfilename(
                    title="Save Graph As",
                    defaultextension=".png",
                    filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")]
                )

                if file_path:
                    img = self.get_image_from_selection(chosen)
                    img.save(file_path)

            rm_nmbr = self.patient_room
            patient_data = retrieve_patient_data(rm_nmbr)["cpap_data"][-1]

            time1 = patient_data["timestamp"]
            time2 = convert_datestring_to_iso_string(chosen)

            self.open_third_window(rm_nmbr, time1, time2)
            popup.destroy()

        ttk.Button(
            popup,
            text="Compare",
            command=compare_action
        ).pack(pady=10)

    def update_cpap_pressure(self):
        """ Enables editing of the CPAP pressure value

        This function replaces the current CPAP pressure label with an entry
        field, allowing the user to input a new pressure value. It pre-fills
        the entry with the existing value and binds validation and submission
        behavior to the input field.

        """
        current_text = self.cpap_value_label.cget("text")
        self.original_pressure = current_text.replace(" cmH2O", "")

        self.cpap_value_label.grid_forget()

        vcmd = (self.win.register(is_valid_pressure), "%P")

        self.cpap_entry = ttk.Entry(
            self.win,
            validate="focusout",
            validatecommand=vcmd
        )
        self.cpap_entry.grid(row=5, column=2)

        self.cpap_entry.insert(0, self.original_pressure)
        self.cpap_entry.focus()

        self.cpap_entry.bind("<Return>", self.save_cpap_pressure)

    def restore_original(self):
        """ Restores the original CPAP pressure value in the entry field

        This function resets the entry field to the previously stored valid
        CPAP pressure value if the user enters invalid input.

        """
        self.cpap_entry.delete(0, tk.END)
        self.cpap_entry.insert(0, self.original_pressure)

    def save_cpap_pressure(self, event=None):
        """ Saves the updated CPAP pressure value

        This function validates the user-entered pressure value and, if valid,
        updates the displayed value in the GUI. It also sends a POST request
        to the backend API to update the pressure in the database.

        If the input is invalid, an error message is displayed and the original
        value is restored.

        """
        value = self.cpap_entry.get()

        if not is_valid_pressure(value):
            messagebox.showerror(
                "Invalid Input",
                "The pressure entered must be between 4 and 25"
            )
            self.restore_original()
            return

        self.cpap_entry.grid_forget()

        self.cpap_value_label = ttk.Label(
            self.win,
            text=value + " cmH2O"
        )
        self.cpap_value_label.grid(row=5, column=2)
        response = requests.post(
            f"{BASE_URL}/monitoring_station/room/{self.patient_room}/pressure",
            json={"cpap_pressure": value}
        )

    def download_image(self, b64_string):
        """ Saves a base64-encoded image to a file

        This function opens a file dialog that allows the user to choose a
        save location and filename. It decodes the provided base64 string
        and writes the image data to a PNG file.

        """
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )

        if not file_path:
            return

        image_bytes = base64.b64decode(b64_string)
        with open(file_path, "wb") as f:
            f.write(image_bytes)

    def refresh_data(self):
        """ Retrieves updated patient data and refreshes the interface

        This function queries the backend for the latest patient data
        associated with the current room. If new CPAP data is available,
        it updates the displayed values and replaces the existing graph
        image.

        The function reschedules itself to run periodically, ensuring
        continuous synchronization with the server.
        """
        try:
            patient_data = retrieve_patient_data(self.patient_room)
            latest = patient_data["cpap_data"][-1]

            new_pressure = str(latest.get("cpap_pressure", ""))
            self.cpap_value_label.config(text=new_pressure + " cmH2O")

            if "timestamp" in latest:
                formatted = convert_iso_string_to_datestring(
                    latest["timestamp"]
                    )
                self.time_label.config(text="Data as of " + formatted)

            if "flow_plot_image" in latest:
                new_graph = load_resized_from_base64(
                    latest["flow_plot_image"],
                    self.win
                )
                self.graph_label.config(image=new_graph)
                self.graph_label.image = new_graph

            if "breathing_rate_bpm" in latest:
                self.breathing_rate_label.config(
                    text=str(latest["breathing_rate_bpm"]) + " bpm"
                )

            if "apnea_count" in latest:
                count = latest["apnea_count"]
                self.apnea_label.config(text=str(count))
                if acceptable_apnea_count(count):
                    self.apnea_label.config(style="TLabel")
                else:
                    self.apnea_label.config(style="Red.TLabel")

        except Exception:
            pass

        self.win.after(30000, self.refresh_data)

    def start_auto_refresh(self):
        """ Starts periodic updates of patient data from the server

        This function initiates a recurring task that retrieves the most recent
        CPAP and patient data for the current room. It ensures that the
        displayed information (pressure, breathing rate, apnea events,
        timestamps, and graph) remains up to date without requiring user
        interaction.

        The function uses Tkinter's after method to schedule updates at a fixed
        interval while keeping the GUI responsive.
        """
        self.refresh_data()

    def open_third_window(self, room_number, time1, time2):
        """ Opens the third window to compare two graphs

        This function creates a new ThirdWindow instance that displays two
        CPAP graphs side-by-side based on the provided timestamps and room
        number.

        """
        ThirdWindow(room_number, time1, time2)
