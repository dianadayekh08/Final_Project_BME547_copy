# =========================
# DIANA'S SECTION
# =========================
from flask import Flask, jsonify, request
from pymongo import MongoClient
import certifi

from patient_server_helper_functions import process_patient_upload

app = Flask(__name__)

HOST = "http://127.0.0.1:5050"
FLASK_HOST = "127.0.0.1"
FLASK_PORT = 5050

uri = (
    "mongodb+srv://dianadayekh08_db_user:"
    "UkfQ13E8EKMIKq4k@clusterbme574.ef8ljzx.mongodb.net/"
    "?appName=ClusterBME574"
)
client = MongoClient(uri, tlsCAFile=certifi.where())
client.admin.command("ping")  # confirms connection
db = client["547FinalProject"]
collection = db["patients"]
commanded_pressure_collection = db["commanded_pressures"]


@app.route("/upload_patient_data", methods=["POST"])
def upload_patient_data_route():
    """Receive uploaded patient data from the patient-side GUI.

    This route is called when the patient-side GUI sends a POST request to
    upload patient information and any available CPAP calculated data. It
    checks that JSON data was received and that the required patient MRN and
    room number are present. It then calls the patient upload helper function
    to create or update the patient record in MongoDB.

    Returns:
        flask.Response: JSON response indicating whether the upload was
            successful or why it failed.
    """
    in_data = request.get_json()

    if in_data is None:
        return jsonify({"message": "No JSON data received."}), 400

    if (
        in_data.get("patient_mrn") is None
        or in_data.get("room_number") is None
    ):
        return jsonify(
            {"message": "patient_mrn and room_number are required."}
        ), 400

    try:
        updated_patient = process_patient_upload(in_data, collection)
    except ValueError as error:
        return jsonify({"message": str(error)}), 400

    print(updated_patient)

    return jsonify({"message": "Upload received successfully."}), 200


@app.route("/set_commanded_pressure", methods=["POST"])
def set_commanded_pressure_route():
    """Store a newly commanded CPAP pressure from the monitoring station.

    This route is called when the monitoring station sends a POST request with
    a patient MRN, room number, and commanded CPAP pressure. It validates that
    JSON data and the required fields were received, then stores the most
    recent commanded pressure in the commanded_pressures MongoDB collection
    using an upsert operation.

    Returns:
        flask.Response: JSON response indicating whether the commanded
            pressure was saved successfully or why the request failed.
    """
    in_data = request.get_json()

    if in_data is None:
        return jsonify({"message": "No JSON data received."}), 400

    patient_mrn = in_data.get("patient_mrn")
    room_number = in_data.get("room_number")
    commanded_pressure = in_data.get("commanded_pressure")

    if (
        patient_mrn is None
        or room_number is None
        or commanded_pressure is None
    ):
        return jsonify(
            {
                "message": (
                    "patient_mrn, room_number, and commanded_pressure "
                    "are required."
                )
            }
        ), 400

    commanded_pressure_collection.update_one(
        {
            "patient_mrn": patient_mrn,
            "room_number": room_number,
        },
        {
            "$set": {
                "patient_mrn": patient_mrn,
                "room_number": room_number,
                "commanded_pressure": commanded_pressure,
            }
        },
        upsert=True,
    )

    return jsonify({"message": "Commanded pressure saved."}), 200


@app.route(
    "/get_commanded_pressure/<patient_mrn>/<room_number>",
    methods=["GET"],
)
def get_commanded_pressure_route(patient_mrn, room_number):
    """Return the latest commanded CPAP pressure for a patient and room.

    This route is called by the patient-side GUI during periodic polling. It
    looks up the commanded pressure associated with the given patient MRN and
    room number in the commanded_pressures MongoDB collection. If no matching
    command is found, it returns None. Otherwise, it returns the stored
    commanded pressure.

    Args:
        patient_mrn (str): Patient medical record number included in the route
            path.
        room_number (str): Patient room number included in the route path.

    Returns:
        flask.Response: JSON response containing the commanded CPAP pressure
            or None if no command is stored.
    """
    pressure_doc = commanded_pressure_collection.find_one(
        {
            "patient_mrn": patient_mrn,
            "room_number": room_number,
        }
    )

    if pressure_doc is None:
        return jsonify({"commanded_pressure": None}), 200

    return jsonify(
        {"commanded_pressure": pressure_doc["commanded_pressure"]}
    ), 200


if __name__ == "__main__":
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=True)

# =========================
# ELLA'S SECTION
# =========================
