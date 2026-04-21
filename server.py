# =========================
# DIANA'S SECTION
# =========================


# =========================
# ELLA'S SECTION
# =========================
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

if __name__ == "__main__":
    app.run()