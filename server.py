# =========================
# DIANA'S SECTION
# =========================
from patient_server_helper_functions import process_patient_upload
from flask import Flask, jsonify, request
from pymongo import MongoClient
import os

app = Flask(__name__)

#MONGO_URI = os.getenv("MONGO_URI")
#client = MongoClient(MONGO_URI)
#db = client["547finalproject"]
#patient_collection = db["patients"]


@app.route("/upload_patient_data", methods=["POST"])
def upload_patient_data_route():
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
        updated_patient = process_patient_upload(in_data, patient_db)
    except ValueError as error:
        return jsonify({"message": str(error)}), 400

    print(updated_patient)

    #patient_collection.insert_one(in_data)

    return jsonify({"message": "Upload received successfully."}), 200

commanded_pressures = {}
@app.route("/get_commanded_pressure/<room_number>", methods=["GET"])
def get_commanded_pressure_route(room_number):
    commanded_pressure = commanded_pressures.get(room_number)
    return jsonify({"commanded_pressure": commanded_pressure}), 200
    
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)
# =========================
# ELLA'S SECTION
# =========================
