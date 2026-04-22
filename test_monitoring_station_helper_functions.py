import pytest
from server import app, collection

from monitoring_station_helper_functions import (
    is_valid_pressure,
    acceptable_apnea_count,
    convert_datestring_to_iso_string,
    convert_iso_string_to_datestring,
    encode_file_to_base64,
    retrieve_occupied_rooms,
    retrieve_patient_data,
    retrieve_picture_string_given_time,
    retrieve_data_entry_times,
    load_from_base64,
    load_resized_from_base64
)


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.mark.parametrize(
    "room_number",
    ["1010", "2020"]
)
def test_get_rooms(client, room_number):

    collection.insert_one({
        "room_number": room_number,
        "cpap_data": []
    })

    try:
        rooms = retrieve_occupied_rooms()
        assert int(room_number) in rooms

    finally:
        collection.delete_many({"room_number": room_number})


@pytest.mark.parametrize(
    "room_number, exists, expected_status",
    [
        ("8888", True, 200),
        ("9999", False, 404)
    ]
)
def test_get_patient(client, room_number, exists, expected_status):

    if exists:
        collection.insert_one({
            "room_number": "8888",
            "patient_mrn": "123",
            "patient_name": "Test Patient",
            "cpap_data": []
        })

    try:
        response = client.get(f"/monitoring_station/room/{room_number}/patient")

        assert response.status_code == expected_status

    finally:
        collection.delete_many({"room_number": "8888"})
