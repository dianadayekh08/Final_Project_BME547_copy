import tkinter as tk


class PatientSideGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Patient-Side GUI Client")

        self.patient_name_var = tk.StringVar()
        self.mrn_var = tk.StringVar()
        self.room_number_var = tk.StringVar()
        self.cpap_pressure_var = tk.StringVar()

        self.build_gui()
