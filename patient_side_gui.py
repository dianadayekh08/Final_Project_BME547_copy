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


    def build_gui(self):
	        tk.Label(self.root, text="Patient Name:").grid(row=0, column=0,
	                                                       padx=10, pady=5,
	                                                       sticky="e")
	        tk.Entry(self.root,
	                 textvariable=self.patient_name_var).grid(row=0, column=1,
	                                                          padx=10, pady=5)

	        tk.Label(self.root, text="MRN:").grid(row=1, column=0,
	                                              padx=10, pady=5,
	                                              sticky="e")
	        tk.Entry(self.root,
	                 textvariable=self.mrn_var).grid(row=1, column=1,
	                                                 padx=10, pady=5)

	        tk.Label(self.root, text="Room Number:").grid(row=2, column=0,
	                                                      padx=10, pady=5,
	                                                      sticky="e")
	        tk.Entry(self.root,
	                 textvariable=self.room_number_var).grid(row=2, column=1,
	                                                         padx=10, pady=5)

	        tk.Label(self.root,
	                 text="CPAP Pressure (cmH2O):").grid(row=3, column=0,
	                                                     padx=10, pady=5,
	                                                     sticky="e")
	        tk.Entry(self.root,
	                 textvariable=self.cpap_pressure_var).grid(row=3, column=1,
	                                                           padx=10, pady=5)