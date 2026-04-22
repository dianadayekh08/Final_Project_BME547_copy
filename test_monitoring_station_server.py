import pytest
from server import app


class FakeCollection:
    """Fake MongoDB collection for testing Ella's monitoring station routes."""

    def __init__(self, patients=None):
        # Store a list of patients to simulate multiple room entries
        self.patients = patients if patients is not None else []
        self.last_update_query = None
        self.last_update_pipeline = None

    def find(self):
        return self.patients

    def find_one(self, query, projection=None):
        for patient in self.patients:
            # Match by room_number
            if "room_number" in query:
                if patient.get("room_number") != str(query["room_number"]):
                    continue
            # Match by cpap_data.timestamp (for get_image)
            if "cpap_data.timestamp" in query:
                ts = query["cpap_data.timestamp"]
                matching = [
                    e for e in patient.get("cpap_data", [])
                    if e.get("timestamp") == ts
                ]
                if not matching:
                    continue
                # Simulate MongoDB positional projection (cpap_data.$)
                if projection and "cpap_data.$" in projection:
                    return {"cpap_data": [matching[0]]}
            return patient
        return None

    def update_one(self, query, pipeline):
        self.last_update_query = query
        self.last_update_pipeline = pipeline


@pytest.fixture
def client(monkeypatch):
    """Return a Flask test client with the fake collection injected."""
    import server
    fake = FakeCollection([
        {
            "room_number": "1",
            "patient_mrn": "AAA",
            "patient_name": "Alice",
            "cpap_data": [
                {
                    "timestamp": "2024-01-01T00:00:00",
                    "cpap_pressure": 8.0,
                    "flow_plot_image": "base64abc",
                },
                {
                    "timestamp": "2024-01-02T00:00:00",
                    "cpap_pressure": 10.0,
                    "flow_plot_image": "base64def",
                },
            ],
        },
        {
            "room_number": "2",
            "patient_mrn": "BBB",
            "patient_name": "Bob",
            "cpap_data": [],
        },
    ])
    monkeypatch.setattr(server, "collection", fake)
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c, fake

    response = c.get("/monitoring_station/rooms")
    assert response.status_code == 200
    rooms = response.get_json()
    assert 1 in rooms
    assert 2 in rooms


def test_get_rooms_no_duplicates(monkeypatch):
    """Duplicate room_number entries in DB should only appear once."""
    import server
    fake = FakeCollection([
        {"room_number": "3", "patient_mrn": "CCC"},
        {"room_number": "3", "patient_mrn": "DDD"},
    ])
    monkeypatch.setattr(server, "collection", fake)
    app.config["TESTING"] = True
    with app.test_client() as c:
        response = c.get("/monitoring_station/rooms")
    rooms = response.get_json()
    assert rooms.count(3) == 1


def test_get_rooms_empty_db(monkeypatch):
    import server
    monkeypatch.setattr(server, "collection", FakeCollection([]))
    app.config["TESTING"] = True
    with app.test_client() as c:
        response = c.get("/monitoring_station/rooms")
    assert response.get_json() == []


def test_get_patient_found(client):
    c, _ = client
    response = c.get("/monitoring_station/room/1/patient")
    assert response.status_code == 200
    data = response.get_json()
    assert data["patient_mrn"] == "AAA"
    assert data["patient_name"] == "Alice"


def test_get_patient_not_found(client):
    c, _ = client
    response = c.get("/monitoring_station/room/99/patient")
    assert response.status_code == 404
    assert response.get_json() == {}


def test_get_times_returns_timestamps(client):
    c, _ = client
    response = c.get("/monitoring_station/room/1/times")
    assert response.status_code == 200
    times = response.get_json()
    assert "2024-01-01T00:00:00" in times
    assert "2024-01-02T00:00:00" in times


def test_get_times_no_cpap_data(client):
    """Room exists but cpap_data is empty — expect 404 and empty list."""
    c, _ = client
    response = c.get("/monitoring_station/room/2/times")
    assert response.status_code == 404
    assert response.get_json() == []


def test_get_times_room_not_found(client):
    c, _ = client
    response = c.get("/monitoring_station/room/99/times")
    assert response.status_code == 404
    assert response.get_json() == []


def test_get_image_found(client):
    c, _ = client
    response = c.get(
        "/monitoring_station/room/1/image/2024-01-01T00:00:00"
    )
    assert response.status_code == 200
    record = response.get_json()
    assert record["timestamp"] == "2024-01-01T00:00:00"
    assert record["flow_plot_image"] == "base64abc"


def test_get_image_wrong_timestamp(client):
    c, _ = client
    response = c.get(
        "/monitoring_station/room/1/image/1999-01-01T00:00:00"
    )
    assert response.status_code == 404
    assert response.get_json() == {}


def test_get_image_wrong_room(client):
    c, _ = client
    response = c.get(
        "/monitoring_station/room/99/image/2024-01-01T00:00:00"
    )
    assert response.status_code == 404

def test_update_pressure_sends_correct_room(client):
    c, fake = client
    response = c.post(
        "/monitoring_station/room/1/pressure",
        json={"cpap_pressure": 12.5},
    )
    assert response.status_code == 200
    assert response.get_json()["status"] == "updated"
    # Confirm update_one was called with the right room
    assert fake.last_update_query == {"room_number": "1"}


def test_update_pressure_records_pipeline(client):
    c, fake = client
    c.post(
        "/monitoring_station/room/1/pressure",
        json={"cpap_pressure": 9.0},
    )
    # Pipeline should be a list (aggregation-style update)
    assert isinstance(fake.last_update_pipeline, list)