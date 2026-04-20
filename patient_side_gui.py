import tkinter as tk
from tkinter import filedialog

from PIL import Image, ImageTk

from cpap_interface_analysis import analyze_cpap_file


class PatientSideGUI:
    def __init__(self, root):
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

        self.build_gui()

    def build_gui(self):
        tk.Label(self.root, text="Patient Name:").grid(
            row=0, column=0, padx=10, pady=5, sticky="e"
        )
        tk.Entry(self.root, textvariable=self.patient_name_var).grid(
            row=0, column=1, padx=10, pady=5
        )

        tk.Label(self.root, text="MRN:").grid(
            row=1, column=0, padx=10, pady=5, sticky="e"
        )
        tk.Entry(self.root, textvariable=self.mrn_var).grid(
            row=1, column=1, padx=10, pady=5
        )

        tk.Label(self.root, text="Room Number:").grid(
            row=2, column=0, padx=10, pady=5, sticky="e"
        )
        tk.Entry(self.root, textvariable=self.room_number_var).grid(
            row=2, column=1, padx=10, pady=5
        )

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
            command=self.select_cpap_file
        ).grid(row=5, column=0, columnspan=2, padx=10, pady=5)

        tk.Label(
            self.root,
            text="CPAP Calculated Data",
            font=("Arial", 12, "bold")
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
            textvariable=self.apnea_count_var
        )
        self.apnea_count_label.grid(
            row=8, column=1, padx=10, pady=5, sticky="w"
        )

        self.flow_plot_label = tk.Label(self.root)
        self.flow_plot_label.grid(
            row=9, column=0, columnspan=2, padx=10, pady=10
        )

    def validate_cpap_pressure(self):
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
        file_path = filedialog.askopenfilename()
        if not file_path:
            return
        self.selected_file_path = file_path
        results = analyze_cpap_file(file_path)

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
        image = Image.open(plot_path)
        image = image.resize((500, 320))
        self.flow_plot_image = ImageTk.PhotoImage(image)
        self.flow_plot_label.config(image=self.flow_plot_image)


def main():
    root = tk.Tk()
    PatientSideGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
