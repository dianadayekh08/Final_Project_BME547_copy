from flask import Flask, request, jsonify
from pymongo import MongoClient

app = Flask(__name__)

uri = "mongodb+srv://dianadayekh08_db_user:UkfQ13E8EKMIKq4k@clusterbme574.ef8ljzx.mongodb.net/?appName=ClusterBME574"

client = MongoClient(uri)
client.admin.command('ping')

db = client["547FinalProject"]
collection = db["patients"]

def retrieve_occupied_rooms():
    room_numbers = []
    entries = collection.find()
    for entry in entries:
        room_numbers += [int(entry["room_number"])]
    
    if len(room_numbers) == 0:
        return None
    else:
        return room_numbers
