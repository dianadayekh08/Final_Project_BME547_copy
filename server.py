from flask import Flask, jsonify, request
from pymongo import MongoClient

app = Flask(__name__)

uri_first_half = "mongodb+srv://dianadayekh08_db_user:UkfQ13E8EKMIKq4k"
uri_second_half = "@clusterbme574.ef8ljzx.mongodb.net/?appName=ClusterBME574"
uri = uri_first_half + uri_second_half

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
    patient_data = collection.find_one({"room_number": str(room)}, {"_id": 0})
    return jsonify(patient_data if patient_data else {})


@app.route("/monitoring_station/room/<room>/times", methods=["GET"])
def get_times(room):
    patient_data = collection.find_one({"room_number": str(room)})

    if not patient_data or "cpap_records" not in patient_data:
        return jsonify([])

    times = [
        entry["timestamp"]
        for entry in patient_data["cpap_records"]
        if "timestamp" in entry
    ]

    return jsonify(times)


@app.route("/monitoring_station/room/<room>/image/<timestamp>", 
           methods=["GET"])
def get_image(room, timestamp):
    result = collection.find_one(
        {
            "room_number": str(room),
            "cpap_records.timestamp": timestamp
        },
        {
            "cpap_records.$": 1,
            "_id": 0
        }
    )

    if not result:
        return jsonify({})

    return jsonify(result["cpap_records"][0])


@app.route("/monitoring_station/room/<room>/pressure", methods=["POST"])
def update_pressure(room):
    pressure = request.json.get("cpap_pressure")

    collection.update_one(
        {"room_number": str(room)},
        {"$set": {"cpap_pressure": pressure}}
    )

    return jsonify({"status": "updated"})


if __name__ == "__main__":
    app.run()
