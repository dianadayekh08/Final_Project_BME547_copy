import pytest
import os
from server import app, collection
from monitoring_station_helper_functions import (
    encode_file_to_base64
)


os.environ["TESTING"] = "True"


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.mark.parametrize("room_number", ["1001", "1002", "1003"])
def test_get_rooms_parametrized(client, room_number):
    collection.insert_one({
        "room_number": room_number,
        "cpap_records": []
    })

    try:
        response = client.get("/monitoring_station/rooms")
        data = response.get_json()
        assert int(room_number) in data
    finally:
        collection.delete_one({"room_number": room_number})


@pytest.mark.parametrize(
    "room_number, expected_status, expected_name",
    [
        ("12", 200, "Test Patient"),
        ("999", 404, None)
    ]
)
def test_get_patient(client, room_number, expected_status, expected_name):

    if room_number == "12":
        collection.insert_one({
            "room_number": "12",
            "patient_mrn": "123",
            "patient_name": "Test Patient",
            "cpap_data": []
        })

    try:
        url = f"/monitoring_station/room/{room_number}/patient"
        response = client.get(url)
        data = response.get_json()

        assert response.status_code == expected_status

        if expected_status == 200:
            assert data["room_number"] == "12"
            assert data["patient_name"] == expected_name
        else:
            assert data == {}

    finally:
        collection.delete_many({"room_number": "12"})


@pytest.mark.parametrize(
    "room_number, expected_status, expected_times",
    [
        (
            "12",
            200,
            [
                "2026-04-07T10:30:00",
                "2026-04-07T11:15:00"
            ]
        ),
        ("999", 404, [])
    ]
)
def test_get_times(client, room_number, expected_status, expected_times):

    if room_number == "12":
        collection.insert_one({
            "room_number": "12",
            "cpap_data": [
                {"timestamp": "2026-04-07T10:30:00"},
                {"timestamp": "2026-04-07T11:15:00"}
            ]
        })

    try:
        url = f"/monitoring_station/room/{room_number}/times"
        response = client.get(url)
        data = response.get_json()

        assert response.status_code == expected_status

        if expected_status == 200:
            assert data == expected_times
        else:
            assert data == []

    finally:
        collection.delete_many({"room_number": "12"})


@pytest.mark.parametrize(
    "timestamp, expected_status, expected_image",
    [
        ("2026-04-07T11:15:00", 200, "Image_2"),
        ("does_not_exist", 404, None)
    ]
)
def test_get_image_parametrized(client, timestamp,
                                expected_status, expected_image):

    collection.insert_one({
        "room_number": "12",
        "cpap_data": [
            {
                "timestamp": "2026-04-07T10:30:00",
                "flow_plot_image": "Image_1"
            },
            {
                "timestamp": "2026-04-07T11:15:00",
                "flow_plot_image": "Image_2"
            }
        ]
    })

    try:
        response = client.get(
            f"/monitoring_station/room/12/image/{timestamp}"
        )
        data = response.get_json()

        assert response.status_code == expected_status

        if expected_status == 200:
            assert data["timestamp"] == "2026-04-07T11:15:00"
            assert data["flow_plot_image"] == expected_image
        else:
            assert data == {}

    finally:
        collection.delete_many({"room_number": "12"})


@pytest.mark.parametrize(
    "payload, expected_status, expected_pressure",
    [
        ({"cpap_pressure": 15}, 200, 15),
        ({"cpap_pressure": 22.5}, 200, 22.5),
    ]
)
def test_update_pressure_parametrized(client, payload,
                                      expected_status, expected_pressure):

    collection.insert_one({
        "room_number": "12",
        "cpap_data": [
            {
                "timestamp": "2026-04-07T10:30:00",
                "cpap_pressure": 10
            }
        ]
    })

    try:
        response = client.post(
            "/monitoring_station/room/12/pressure",
            json=payload
        )

        assert response.status_code == expected_status

        if expected_status == 200:
            updated_doc = collection.find_one({"room_number": "12"})
            last_entry = updated_doc["cpap_data"][-1]

            assert last_entry["cpap_pressure"] == expected_pressure

    finally:
        collection.delete_many({"room_number": "12"})
