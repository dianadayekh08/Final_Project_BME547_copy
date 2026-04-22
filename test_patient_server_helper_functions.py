import pytest

from patient_server_helper_functions import process_patient_upload


class FakeCollection:
    def __init__(self, patient=None):
        self.patient = patient

    def find_one(self, query):
        if self.patient is None:
            return None
        if self.patient["patient_mrn"] == query["patient_mrn"]:
            return self.patient
        return None

    def insert_one(self, document):
        self.patient = document

    def update_one(self, query, update):
        if "$set" in update:
            self.patient.update(update["$set"])
        if "$push" in update:
            self.patient["cpap_data"].append(update["$push"]["cpap_data"])


def test_process_patient_upload_new_patient_no_cpap():
    fake_collection = FakeCollection()

    in_data = {
        "patient_mrn": "123",
        "room_number": "A101",
        "patient_name": "Diana",
    }

    result = process_patient_upload(in_data, fake_collection)

    assert result == {
        "patient_mrn": "123",
        "room_number": "A101",
        "patient_name": "Diana",
        "cpap_data": [],
    }


def test_process_patient_upload_new_patient_with_cpap():
    fake_collection = FakeCollection()

    in_data = {
        "patient_mrn": "123",
        "room_number": "A101",
        "patient_name": "Diana",
        "cpap_pressure": 10,
        "breathing_rate_bpm": 15.5,
        "apnea_count": 2,
        "flow_plot_image": "abc123",
    }

    result = process_patient_upload(in_data, fake_collection)

    assert result["patient_mrn"] == "123"
    assert result["room_number"] == "A101"
    assert result["patient_name"] == "Diana"
    assert len(result["cpap_data"]) == 1


def test_process_patient_upload_room_number_change():
    fake_collection = FakeCollection(
        {
            "patient_mrn": "123",
            "room_number": "A101",
            "patient_name": "Diana",
            "cpap_data": [],
        }
    )

    in_data = {
        "patient_mrn": "123",
        "room_number": "B202",
    }

    with pytest.raises(ValueError):
        process_patient_upload(in_data, fake_collection)


def test_process_patient_upload_existing_patient_adds_cpap():
    fake_collection = FakeCollection(
        {
            "patient_mrn": "123",
            "room_number": "A101",
            "patient_name": "Diana",
            "cpap_data": [],
        }
    )

    in_data = {
        "patient_mrn": "123",
        "room_number": "A101",
        "cpap_pressure": 10,
        "breathing_rate_bpm": 15.5,
        "apnea_count": 2,
        "flow_plot_image": "abc123",
    }

    result = process_patient_upload(in_data, fake_collection)

    assert len(result["cpap_data"]) == 1
    assert result["cpap_data"][0]["cpap_pressure"] == 10
    assert "received_at" in result["cpap_data"][0]
