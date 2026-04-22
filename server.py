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

# =========================
# ELLA'S SECTION
# =========================


@app.route("/monitoring_station/rooms", methods=["GET"])
def get_rooms():
    """ Implement GET route to retrieve occupied room numbers

    This function implements the /monitoring_station/rooms route of the
    server. It queries the database for all patient entries and extracts
    unique room numbers. Each room number is converted to an integer and
    added to a list if it is not already present.

    The final list of occupied room numbers is returned as a JSON response
    along with an HTTP status code.

    Returns:
        tuple: list: list of occupied room numbers
    """
    room_numbers = []

    for entry in collection.find():
        try:
            rn = int(entry["room_number"])
            if rn not in room_numbers:
                room_numbers.append(rn)
        except KeyError:
            pass

    return jsonify(room_numbers)


@app.route("/monitoring_station/room/<room>/patient", methods=["GET"])
def get_patient(room):
    """ Implement GET route to retrieve patient data for a room

    This function implements the /monitoring_station/room/<room>/patient
    route of the server. It receives the room number as a variable URL
    parameter and queries the database for the corresponding patient data.

    If a matching patient is found, the patient data is returned with a
    success status code. If no patient is found, an empty response is
    returned with a 404 status code.

    Args:
        room (str): the room number of the patient

    Returns:
        tuple:
            dict: patient data if found, otherwise empty dictionary
            int: HTTP status code (200 if found, 404 if not found)

    """
    patient_data = collection.find_one(
        {"room_number": str(room)},
        {"_id": 0}
    )

    if patient_data:
        return jsonify(patient_data), 200

    return jsonify({}), 404


@app.route("/monitoring_station/room/<room>/times", methods=["GET"])
def get_times(room):
    """ Implement GET route to retrieve CPAP record timestamps

    This function implements the /monitoring_station/room/<room>/times
    route of the server. It retrieves the patient data for the specified
    room and extracts all timestamps from the cpap_data field.

    If no patient data exists or no CPAP records are found, an empty list
    is returned with a 404 status code. Otherwise, a list of timestamps
    is returned with a 200 status code.

    Args:
        room (str): the room number of the patient

    Returns:
        tuple:
            list: list of timestamp strings for CPAP records
            int: HTTP status code (200 if successful, 404 if no data)

    """
    patient_data = collection.find_one({"room_number": str(room)})

    if not patient_data or "cpap_data" not in patient_data:
        return jsonify([]), 404

    times = [
        entry["timestamp"]
        for entry in patient_data["cpap_data"]
        if "timestamp" in entry
    ]
    if len(times) == 0:
        return jsonify([]), 404
    else:
        return jsonify(times), 200


@app.route("/monitoring_station/room/<room>/image/<timestamp>",
           methods=["GET"])
def get_image(room, timestamp):
    """ Implement GET route to retrieve a CPAP record by timestamp

    This function implements the
    /monitoring_station/room/<room>/image/<timestamp> route of the server.
    It receives both the room number and timestamp as variable URL
    parameters and queries the database for the matching CPAP record.

    If a matching record is found, the corresponding CPAP record (including
    the base64-encoded flow image) is returned with a success status code.
    If no record is found, an empty response is returned with a 404 status
    code.

    Args:
        room (str): the room number of the patient
        timestamp (str): ISO-formatted timestamp of the desired CPAP record

    Returns:
        tuple:
            dict: CPAP record if found, otherwise empty dictionary
            int: HTTP status code (200 if found, 404 if not found)

    """
    result = collection.find_one(
        {
            "room_number": str(room),
            "cpap_data.timestamp": timestamp
        },
        {
            "cpap_data.$": 1,
            "_id": 0
        }
    )

    if not result:
        return jsonify({}), 404

    return jsonify(result["cpap_data"][0]), 200


@app.route("/monitoring_station/room/<room>/pressure", methods=["POST"])
def update_pressure(room):
    """ Implement POST route to update CPAP pressure

    This function implements the /monitoring_station/room/<room>/pressure
    route of the server. It receives a JSON request containing a new CPAP
    pressure value and updates the corresponding patient's record in the
    database.

    The expected JSON input format is:
        {
            "cpap_pressure": <float or int>
        }

    If the pressure value is missing, the request is considered invalid and
    an error response is returned. Otherwise, the database is updated and
    a success message is returned.

    Args:
        room (str): the room number of the patient

    Returns:
        tuple:
            dict: status message indicating success or failure
            int: HTTP status code

    """
    pressure = request.json.get("cpap_pressure")
    collection.update_one(
        {"room_number": room},
        [
            {
                "$set": {
                    "cpap_data": {
                        "$concatArrays": [
                            {
                                "$slice": [
                                    "$cpap_data",
                                    {"$subtract": [{"$size": "$cpap_data"}, 1]}
                                ]
                            },
                            [
                                {
                                    "$mergeObjects": [
                                        {"$arrayElemAt": ["$cpap_data", -1]},
                                        {"cpap_pressure": str(pressure)}
                                    ]
                                }
                            ]
                        ]
                    }
                }
            }
        ]
    )

    return jsonify({"status": "updated"}), 200


if __name__ == "__main__":
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=True)
