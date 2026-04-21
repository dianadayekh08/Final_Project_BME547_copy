import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from pymongo import MongoClient
from datetime import datetime
import base64
import io
from PIL import Image, ImageTk
from tkinter import filedialog
from monitoring_station_gui_third_window import ThirdWindow

uri_first_half = "mongodb+srv://dianadayekh08_db_user:UkfQ13E8EKMIKq4k"
uri_second_half = "@clusterbme574.ef8ljzx.mongodb.net/?appName=ClusterBME574"
uri = uri_first_half + uri_second_half

client = MongoClient(uri)
client.admin.command('ping')

db = client["547FinalProject"]
collection = db["patients"]


def retrieve_patient_data(patient_room):
    patient_data = collection.find_one({"room_number": str(patient_room)})
    return patient_data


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
                time_formatted = convert_iso_string_to_datestring(time_recorded)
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


class SecondWindow:

    def __init__(self, patient_room):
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

        patient_mrn = patient_data["mrn"]
        ttk.Label(self.win,
                  text="Patient MRN: "
                  ).grid(row=3, column=1)
        ttk.Label(self.win,
                  text=str(patient_mrn)
                  ).grid(row=3, column=2)

        name = patient_data["patient_name"]
        ttk.Label(self.win,
                  text="Patient Name: "
                  ).grid(row=4, column=1)
        ttk.Label(self.win,
                  text=name,
                  ).grid(row=4, column=2)

        latest_cpap_record = patient_data["cpap_records"][-1]
        latest_cpap_pressure = patient_data["cpap_pressure"]
        ttk.Label(self.win,
                  text="Latest recorded CPAP pressure: "
                  ).grid(row=5, column=1)
        self.cpap_value_label = ttk.Label(
            self.win,
            text=str(latest_cpap_pressure) + " cmH2O"
        )
        self.cpap_value_label.grid(row=5, column=2)

        try:
            breathing_rate = latest_cpap_record["breathing_rate_bpm"]
            ttk.Label(self.win,
                      text="Breathing rate: "
                      ).grid(row=6, column=1)
            ttk.Label(self.win,
                      text=str(breathing_rate) + "bpm"
                      ).grid(row=6, column=2)
        except KeyError:
            pass

        try:
            apnea_count = latest_cpap_record["apnea_count"]

            if apnea_count >= 2:
                ttk.Label(self.win,
                          text="Apnea Events: "
                          ).grid(row=7, column=1)
                style = ttk.Style()
                style.configure("Red.TLabel", foreground="red")
                ttk.Label(self.win,
                          text=str(apnea_count),
                          style="Red.TLabel",
                          ).grid(row=7, column=2)
            else:
                ttk.Label(self.win,
                          text="Apnea Events: "
                          ).grid(row=7, column=1)
                ttk.Label(self.win,
                          text=str(apnea_count),
                          ).grid(row=7, column=2)
        except KeyError:
            pass

        try:
            time_recorded = latest_cpap_record["timestamp"]
            time_formatted = convert_iso_string_to_datestring(time_recorded)
            self.time_label = ttk.Label(self.win,
                                        text="Data as of "+time_formatted
                                        ).grid(row=8, column=1, columnspan=2)

        except KeyError:
            pass

        try:
            graph = load_resized_from_base64(
                latest_cpap_record["flow_image"],
                self.win
            )

            graph_label = ttk.Label(self.win, image=graph)
            graph_label.image = graph
            graph_label.grid(row=2, column=3, rowspan=6, columnspan=2)

            save_button = ttk.Button(
                self.win,
                text="Save Image",
                command=lambda: self.download_image(
                    latest_cpap_record["flow_image"]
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

    def close_cmd(self):
        self.win.destroy()

    def open_compare_popup(self):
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
            patient_data = retrieve_patient_data(rm_nmbr)["cpap_records"][-1]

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
        current_text = self.cpap_value_label.cget("text")
        self.original_pressure = current_text.replace(" cmH2O", "")

        self.cpap_value_label.grid_forget()

        vcmd = (self.win.register(self.validate_pressure), "%P")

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
        self.cpap_entry.delete(0, tk.END)
        self.cpap_entry.insert(0, self.original_pressure)

    def validate_pressure(self, new_value):
        if new_value == "":
            self.restore_original()
            return False

        try:
            value = float(new_value)
            if 4 <= value <= 25:
                return True
            else:
                self.restore_original()
                return False
        except ValueError:
            self.restore_original()
            return False

    def is_valid_pressure(self, value):
        try:
            value = float(value)
            return 4 <= value <= 25
        except ValueError:
            return False

    def save_cpap_pressure(self, event=None):
        value = self.cpap_entry.get()

        if not self.is_valid_pressure(value):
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

    def download_image(self, b64_string):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )

        if not file_path:
            return

        image_bytes = base64.b64decode(b64_string)
        with open(file_path, "wb") as f:
            f.write(image_bytes)

    def open_third_window(self, room_number, time1, time2):
        ThirdWindow(room_number, time1, time2)

