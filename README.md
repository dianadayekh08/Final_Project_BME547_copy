# final-project-Alan-Dayekh

# CPAP Monitoring Station

A full-stack application for monitoring CPAP therapy data in real time. The system includes a patient-side GUI for uploading CPAP session data, a Flask server for storing and serving patient records, and a monitoring station GUI for clinical staff to review and manage patient data.

# License
This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Authors

* Ella Alan
* Diana Dayekh

---

## Features

* **Patient-Side GUI**
  * Enter patient identifiers (MRN, room number, optional name).
  * Select and analyze a CPAP data file to compute breathing rate and apnea count.
  * View the flow-versus-time plot generated from the CPAP file.
  * Upload patient data and CPAP results to the server.
  * Poll the server every 30 seconds for newly commanded CPAP pressure values.
  * Reset the interface for a new patient session.

* **Monitoring Station GUI**
  * Select an occupied patient room from a live-updating dropdown.
  * View patient MRN, name, latest CPAP pressure, breathing rate, apnea event count, and flow graph.
  * Apnea counts above the acceptable threshold are highlighted in red.
  * Update the commanded CPAP pressure and push it to the server.
  * Save the latest flow graph as a PNG file.
  * Compare two flow graphs side-by-side using timestamped selections.
  * Auto-refresh all displayed data every 30 seconds.

* **Server**
  * Store and update patient records in MongoDB.
  * Serve patient data, CPAP records, and timestamps to the monitoring station.
  * Accept commanded CPAP pressure updates from the monitoring station.
  * Return the latest commanded pressure to the patient-side GUI during polling.

---

## Project Structure

```
.
├── server.py 
├── patient_side_gui.py
├── patient_api_helper_functions.py
├── patient_server_helper_functions.py
├── cpap_interface_analysis.py
├── monitoring_station_gui_main.py
├── monitoring_station_gui_second_window.py
├── monitoring_station_gui_third_window.py
├── monitoring_station_helper_functions.py
├── test_patient_api_helper_functions.py
├── test_patient_server_helper_functions.py
└── test_cpap_interface_analysis.py
```

---

## Installation

1. Clone the repository:
```bash
git clone <repository_url>
cd <repository_directory>
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the server:
```bash
python server.py
```

5. Launch the patient-side GUI:
```bash
python patient_side_gui.py
```

6. Launch the monitoring station GUI:
```bash
python monitoring_station_gui_main.py
```

---

## API Endpoints

### Patient Routes

* **POST `/upload_patient_data`**
  Upload patient information and CPAP results from the patient-side GUI.
  **Input JSON**:
  ```json
  {
    "patient_mrn": "<str>",
    "room_number": "<str>",
    "patient_name": "<str, optional>",
    "cpap_pressure": "<float, optional>",
    "breathing_rate_bpm": "<float, optional>",
    "apnea_count": "<int, optional>",
    "flow_plot_image": "<base64 string, optional>"
  }
  ```

* **POST `/set_commanded_pressure`**
  Store a newly commanded CPAP pressure from the monitoring station.
  **Input JSON**:
  ```json
  {
    "patient_mrn": "<str>",
    "room_number": "<str>",
    "commanded_pressure": "<float>"
  }
  ```

* **GET `/get_commanded_pressure/<patient_mrn>/<room_number>`**
  Return the latest commanded CPAP pressure for a given patient and room.

---

### Monitoring Station Routes

* **GET `/monitoring_station/rooms`**
  Retrieve a list of all currently occupied room numbers.

* **GET `/monitoring_station/room/<room>/patient`**
  Retrieve all patient data for a given room, including all CPAP records.

* **GET `/monitoring_station/room/<room>/times`**
  Retrieve all CPAP record timestamps for a given room.

* **GET `/monitoring_station/room/<room>/image/<timestamp>`**
  Retrieve a specific CPAP record (including the base64 flow image) by room and timestamp.

* **POST `/monitoring_station/room/<room>/pressure`**
  Update the CPAP pressure in the most recent CPAP record for a given room.
  **Input JSON**:
  ```json
  {
    "cpap_pressure": "<float>"
  }
  ```

---

## Overall Flow

1. The patient enters their MRN, room number, and optional name and CPAP pressure in the patient-side GUI.
2. The patient selects a CPAP file, which is analyzed locally to compute breathing rate, apnea count, and a flow-versus-time plot.
3. The GUI displays the results and the flow plot.
4. When the user clicks **Upload Results**, the GUI sends all data to the Flask server, which stores or updates the patient record in MongoDB.
5. The GUI polls the server every 30 seconds for a commanded CPAP pressure; if a new command is found, the pressure entry field is updated automatically.
6. On the monitoring station, clinical staff select a room from the dropdown to open the second window, which displays the latest patient data and graph, refreshing every 30 seconds.
7. Staff can update the commanded CPAP pressure, save the flow graph as a PNG, or open the third window to compare two graphs side-by-side.
8. The **Reset Device** button on the patient-side GUI clears all fields so the interface can be reused for a new patient.

A video of the working product can be accessed with this link: https://duke.box.com/s/4jb4jxd4dtx4mjmkq90z0llvejat74oz

---

## Dependencies
Dependencies can be found in the requirements.txt file

Install via:
```bash
pip install -r requirements.txt
```

---

## Notes

* The server connects to a hosted MongoDB Atlas cluster. Ensure network access is permitted.
* The server is run on http://vcm-52565.vm.duke.edu:5000/.
* CPAP pressure values are validated to be between 4 and 25 cmH2O.
* Apnea counts of 2 or more are flagged in red in the monitoring station GUI.
* This project is designed for educational purposes and does not include authentication or encryption.
