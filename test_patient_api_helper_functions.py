import pytest
import base64
from patient_api_helper_functions import (
    build_patient_payload,
    encode_image_to_base64,
    get_commanded_pressure,
    upload_patient_data,
)
import requests


@pytest.mark.parametrize(
    "mrn, room_number, patient_name, expected",
    [
        ("123", "A101", "", {
            "patient_mrn": "123",
            "room_number": "A101",
        }),
        ("456", "B202", "Diana", {
            "patient_mrn": "456",
            "room_number": "B202",
            "patient_name": "Diana",
        }),
    ],
)
def test_build_patient_payload_basic(
    mrn, room_number, patient_name, expected
):
    result = build_patient_payload(
        mrn=mrn,
        room_number=room_number,
        patient_name=patient_name,
    )
    assert result == expected


@pytest.mark.parametrize(
    (
        "mrn, room_number, patient_name, cpap_pressure, "
        "breathing_rate_bpm, apnea_count, plot_path"
    ),
    [
        ("123", "A101", "Diana", "10", None, 2, "plot.png"),
        ("123", "A101", "Diana", "10", 15.5, None, "plot.png"),
        ("123", "A101", "Diana", "10", 15.5, 2, ""),
        ("123", "A101", "Diana", "", 15.5, 2, "plot.png"),
    ],
)
def test_build_patient_payload_without_complete_cpap_data(
    mrn,
    room_number,
    patient_name,
    cpap_pressure,
    breathing_rate_bpm,
    apnea_count,
    plot_path,
):
    result = build_patient_payload(
        mrn=mrn,
        room_number=room_number,
        patient_name=patient_name,
        cpap_pressure=cpap_pressure,
        breathing_rate_bpm=breathing_rate_bpm,
        apnea_count=apnea_count,
        plot_path=plot_path,
    )

    assert result["patient_mrn"] == mrn
    assert result["room_number"] == room_number
    assert result["patient_name"] == patient_name
    assert "cpap_pressure" not in result
    assert "breathing_rate_bpm" not in result
    assert "apnea_count" not in result
    assert "flow_plot_image" not in result


def test_build_patient_payload_with_complete_cpap_data(tmp_path):
    plot_file = tmp_path / "plot.png"
    plot_file.write_bytes(b"hello")

    result = build_patient_payload(
        mrn="123",
        room_number="A101",
        patient_name="Diana",
        cpap_pressure="10",
        breathing_rate_bpm=15.5,
        apnea_count=2,
        plot_path=str(plot_file),
    )

    assert result["patient_mrn"] == "123"
    assert result["room_number"] == "A101"
    assert result["patient_name"] == "Diana"
    assert result["cpap_pressure"] == 10
    assert result["breathing_rate_bpm"] == 15.5
    assert result["apnea_count"] == 2
    assert result["flow_plot_image"] == base64.b64encode(b"hello").decode(
        "utf-8"
    )


def test_encode_image_to_base64(tmp_path):
    test_file = tmp_path / "test_file.txt"
    test_file.write_bytes(b"abc")

    result = encode_image_to_base64(str(test_file))

    expected = base64.b64encode(b"abc").decode("utf-8")
    assert result == expected


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return self.response_data

    def __init__(self, response_data):
        self.response_data = response_data


def test_upload_patient_data(monkeypatch):
    server_url = "http://testserver/upload_patient_data"
    payload = {"patient_mrn": "123", "room_number": "A101"}

    def fake_post(url, json, timeout):
        assert url == server_url
        assert json == payload
        assert timeout == 10
        return FakeResponse(
            {"message": "Upload received successfully."}
        )

    monkeypatch.setattr(requests, "post", fake_post)

    result = upload_patient_data(server_url, payload)

    assert result == {"message": "Upload received successfully."}


def test_get_commanded_pressure(monkeypatch):
    server_url = "http://testserver/get_commanded_pressure/123/A101"

    def fake_get(url, timeout):
        assert url == server_url
        assert timeout == 10
        return FakeResponse({"commanded_pressure": 8})

    monkeypatch.setattr(requests, "get", fake_get)

    result = get_commanded_pressure(server_url)

    assert result == {"commanded_pressure": 8}

