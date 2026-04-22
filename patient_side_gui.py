import tkinter as tk
from tkinter import filedialog

from PIL import Image, ImageTk

from cpap_interface_analysis import analyze_cpap_file
from patient_api_helper_functions import (
    build_patient_payload,
    get_commanded_pressure,
    upload_patient_data,
)

HOST = "http://67.159.77.97:5000/"


class PatientSideGUI:
    def __init__(self, root):
        """Initialize the patient-side GUI application.

        This constructor stores the root Tkinter window, sets the GUI window
        title, initializes all Tkinter string variables used to collect and
        display patient and CPAP information, and creates placeholders for the
        selected file path and flow plot image. It then calls the GUI-building
        helper method to create and arrange all widgets in the application
        window.

        Args:
            root (tk.Tk): Root Tkinter window for the GUI application.

        Returns:
            None
        """
        self.root = root
        self.root.title("Patient-Side GUI Client")

        self.patient_name_var = tk.StringVar()
        self.mrn_var = tk.StringVar()
        self.room_number_var = tk.StringVar()
        self.cpap_pressure_var = tk.StringVar()
        self.cpap_message_var = tk.StringVar()

        self.selected_file_path = ""

        self.breathing_rate_var = tk.StringVar()
        self.apnea_count_var = tk.StringVar()
        self.flow_plot_image = None

        self.current_breathing_rate_bpm = None
        self.current_apnea_count = None
        self.current_plot_path = ""

        self.has_uploaded_initial_data = False
        self.last_commanded_pressure = None

        self.build_gui()

        self.root.after(30000, self.poll_for_commanded_pressure)

    def build_gui(self):
        """Create and place widgets used in the patient-side GUI.

        This helper method creates the labels, entry boxes, button, and
        result display areas used in the patient-side GUI. It also places each
        widget in the window using the grid layout so the patient information,
        CPAP inputs, calculated results, and plot area appear in the correct
        positions.

        Returns:
            None
        """
        tk.Label(self.root, text="Patient Name:").grid(
            row=0, column=0, padx=10, pady=5, sticky="e"
        )
        tk.Entry(self.root, textvariable=self.patient_name_var).grid(
            row=0, column=1, padx=10, pady=5
        )

        tk.Label(self.root, text="MRN:").grid(
            row=1, column=0, padx=10, pady=5, sticky="e"
        )
        self.mrn_entry = tk.Entry(self.root, textvariable=self.mrn_var)
        self.mrn_entry.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(self.root, text="Room Number:").grid(
            row=2, column=0, padx=10, pady=5, sticky="e"
        )
        self.room_number_entry = tk.Entry(
            self.root,
            textvariable=self.room_number_var,
        )
        self.room_number_entry.grid(row=2, column=1, padx=10, pady=5)

        tk.Label(self.root, text="CPAP Pressure (cmH2O):").grid(
            row=3, column=0, padx=10, pady=5, sticky="e"
        )
        tk.Entry(self.root, textvariable=self.cpap_pressure_var).grid(
            row=3, column=1, padx=10, pady=5
        )

        tk.Label(self.root, textvariable=self.cpap_message_var).grid(
            row=4, column=0, columnspan=2, padx=10, pady=5
        )

        tk.Button(
            self.root,
            text="Select & Analyze a CPAP File",
            command=self.select_cpap_file,
        ).grid(row=5, column=0, columnspan=2, padx=10, pady=5)

        tk.Label(
            self.root,
            text="CPAP Calculated Data",
            font=("Arial", 12, "bold"),
        ).grid(row=6, column=0, columnspan=2, padx=10, pady=(15, 5))

        tk.Label(self.root, text="Breathing Rate (breaths/min):").grid(
            row=7, column=0, padx=10, pady=5, sticky="e"
        )
        tk.Label(self.root, textvariable=self.breathing_rate_var).grid(
            row=7, column=1, padx=10, pady=5, sticky="w"
        )

        tk.Label(self.root, text="Number of Apnea Events:").grid(
            row=8, column=0, padx=10, pady=5, sticky="e"
        )
        self.apnea_count_label = tk.Label(
            self.root,
            textvariable=self.apnea_count_var,
        )
        self.apnea_count_label.grid(
            row=8, column=1, padx=10, pady=5, sticky="w"
        )

        self.flow_plot_label = tk.Label(self.root)
        self.flow_plot_label.grid(
            row=9, column=0, columnspan=2, padx=10, pady=10
        )

        tk.Button(
            self.root,
            text="Upload Results",
            command=self.upload_to_server,
        ).grid(row=10, column=0, columnspan=2, padx=10, pady=10)

        tk.Button(
            self.root,
            text="Reset Device",
            command=self.reset_device,
        ).grid(row=11, column=0, columnspan=2, padx=10, pady=10)

    def validate_cpap_pressure(self):
        """Validate the entered CPAP pressure value.

        This helper method gets the CPAP pressure entered by the user and
        checks that it is not empty, can be converted to an integer, and is
        within the allowed range of 4 to 25 cmH2O. If the input is invalid,
        it updates the GUI message with an error message. If the input is
        valid, it clears the message.

        Returns:
            bool: True if the CPAP pressure is valid and False otherwise.
        """
        pressure_text = self.cpap_pressure_var.get().strip()
        if pressure_text == "":
            self.cpap_message_var.set("CPAP pressure is required.")
            return False
        try:
            pressure_value = int(pressure_text)
        except ValueError:
            self.cpap_message_var.set("CPAP pressure must be an integer.")
            return False

        if pressure_value < 4 or pressure_value > 25:
            self.cpap_message_var.set(
                "CPAP pressure must be between 4 and 25."
            )
            return False

        self.cpap_message_var.set("")
        return True

    def select_cpap_file(self):
        """Open a file dialog so the user can choose a CPAP data file.

        This helper method opens a file dialog so the user can choose a CPAP
        data file. If a file is selected, the method saves the file path,
        calls the CPAP analysis helper function, and updates the GUI with the
        breathing rate, apnea count results, and flow vs time curve. It also
        changes the apnea count text color to red if the apnea count is 2 or
        more and black otherwise (default GUI color). Finally, it displays
        the saved flow-versus-time plot in the GUI.

        Returns:
            None
        """
        file_path = filedialog.askopenfilename()
        if not file_path:
            return
        self.selected_file_path = file_path
        results = analyze_cpap_file(file_path)

        self.current_breathing_rate_bpm = results["breathing_rate_bpm"]
        self.current_apnea_count = results["apnea_count"]
        self.current_plot_path = results["plot_path"]

        self.breathing_rate_var.set(
            f"{results['breathing_rate_bpm']:.2f}"
        )
        self.apnea_count_var.set(str(results["apnea_count"]))

        if results["apnea_count"] >= 2:
            self.apnea_count_label.config(fg="red")
        else:
            self.apnea_count_label.config(fg="black")

        self.display_flow_plot(results["plot_path"])

    def display_flow_plot(self, plot_path):
        """Display the saved flow plot image in the GUI.

        This helper method opens the saved plot image, resizes it to fit the
        GUI window, converts it to a format Tkinter can display, and updates
        the plot label with the image.

        Args:
            plot_path (str): Path to the saved flow-versus-time plot image.

        Returns:
            None
        """
        image = Image.open(plot_path)
        image = image.resize((500, 320))
        self.flow_plot_image = ImageTk.PhotoImage(image)
        self.flow_plot_label.config(image=self.flow_plot_image)

    def lock_patient_identifiers(self):
        """Disable the MRN and room number entry fields after initial upload.

        This helper method is called in patient_side_gui.py inside the
        upload_to_server method after the first successful upload. It
        deactivates the MRN and room number entry boxes so they remain visible
        in the GUI but can no longer be edited for the current patient.

        Returns:
            None
        """
        self.mrn_entry.config(state="disabled")
        self.room_number_entry.config(state="disabled")

    def upload_to_server(self):
        """Upload the current patient and CPAP information to the server.

        This helper method is called in patient_side_gui.py when the user
        presses the Upload Results button. It first checks that both the MRN
        and room number have been entered. It then builds the upload payload
        from the current GUI entries and any available CPAP calculated data,
        sends that payload to the server, and updates the GUI message to show
        whether the upload succeeded or failed. After the first successful
        upload, it also locks the MRN and room number entry fields.

        Returns:
            None
        """
        mrn = self.mrn_var.get().strip()
        room_number = self.room_number_var.get().strip()

        if mrn == "" or room_number == "":
            self.cpap_message_var.set("MRN and room number are required.")
            return

        payload = build_patient_payload(
            mrn=mrn,
            room_number=room_number,
            patient_name=self.patient_name_var.get().strip(),
            cpap_pressure=self.cpap_pressure_var.get().strip(),
            breathing_rate_bpm=self.current_breathing_rate_bpm,
            apnea_count=self.current_apnea_count,
            plot_path=self.current_plot_path,
        )

        try:
            upload_patient_data(
                f"{HOST}/upload_patient_data",
                payload,
            )

            if not self.has_uploaded_initial_data:
                self.lock_patient_identifiers()
                self.has_uploaded_initial_data = True

            self.cpap_message_var.set("Upload successful.")
        except Exception as error:
            self.cpap_message_var.set(f"Upload failed: {error}")

    def poll_for_commanded_pressure(self):
        """Periodically query the server for a newly commanded CPAP pressure.

        This helper method is first scheduled in patient_side_gui.py inside
        the __init__ method using self.root.after. It checks whether both the
        patient MRN and room number are available, sends a request to the
        server for the latest commanded CPAP pressure for that patient and
        room, and updates the CPAP pressure entry only if the returned
        pressure is new. The method then reschedules itself to run again after
        30 seconds.

        Returns:
            None
        """
        patient_mrn = self.mrn_var.get().strip()
        room_number = self.room_number_var.get().strip()

        if patient_mrn == "" or room_number == "":
            self.root.after(30000, self.poll_for_commanded_pressure)
            return

        try:
            response_data = get_commanded_pressure(
                f"{HOST}/get_commanded_pressure/{patient_mrn}/{room_number}"
            )
            commanded_pressure = response_data.get("commanded_pressure")

            if (
                commanded_pressure is not None
                and commanded_pressure != self.last_commanded_pressure
            ):
                self.cpap_pressure_var.set(str(commanded_pressure))
                self.last_commanded_pressure = commanded_pressure

        except Exception:
            pass

        self.root.after(30000, self.poll_for_commanded_pressure)

    def reset_device(self):
        """Reset the GUI so it can be used for a new patient.

        This helper method is called in patient_side_gui.py when the user
        presses the Reset Device button. It clears all patient entries,
        removes all displayed CPAP calculated data and the flow plot image,
        resets all stored patient and CPAP state variables, and reactivates
        the MRN and room number entry fields so a new patient can be entered
        without carrying over data from the previous patient.

        Returns:
            None
        """
        self.patient_name_var.set("")
        self.mrn_var.set("")
        self.room_number_var.set("")
        self.cpap_pressure_var.set("")
        self.cpap_message_var.set("")

        self.breathing_rate_var.set("")
        self.apnea_count_var.set("")
        self.apnea_count_label.config(fg="black")

        self.flow_plot_label.config(image="")
        self.flow_plot_image = None

        self.selected_file_path = ""
        self.current_breathing_rate_bpm = None
        self.current_apnea_count = None
        self.current_plot_path = ""

        self.has_uploaded_initial_data = False
        self.last_commanded_pressure = None

        self.mrn_entry.config(state="normal")
        self.room_number_entry.config(state="normal")


def main():
    root = tk.Tk()
    PatientSideGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
