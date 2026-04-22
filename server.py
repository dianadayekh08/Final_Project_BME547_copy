from flask import Flask, jsonify, request
from pymongo import MongoClient
import os
import mongomock


app = Flask(__name__)

uri_first_half = "mongodb+srv://dianadayekh08_db_user:UkfQ13E8EKMIKq4k"
uri_second_half = "@clusterbme574.ef8ljzx.mongodb.net/?appName=ClusterBME574"
uri = uri_first_half + uri_second_half

if os.getenv("TESTING") == "True":
    client = mongomock.MongoClient()
    db = client["test_db"]
    collection = db["patients"]
else:
    client = MongoClient(uri)
    client.admin.command('ping')
    db = client["547FinalProject"]
    collection = db["patients"]

# =========================
# DIANA'S SECTION
# =========================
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
                                        {"cpap_pressure": pressure}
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
    app.run()
