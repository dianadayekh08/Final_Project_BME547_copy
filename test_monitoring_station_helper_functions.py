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
        response = client.get("/monitoring_station/rooms")
        data = response.get_json()

        assert response.status_code == 200
        assert int(room_number) in data

    finally:
        collection.delete_many({"room_number": room_number})
