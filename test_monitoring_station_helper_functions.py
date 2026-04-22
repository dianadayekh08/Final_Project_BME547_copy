import pytest
from server import app
from monitoring_station_helper_functions import collection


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
