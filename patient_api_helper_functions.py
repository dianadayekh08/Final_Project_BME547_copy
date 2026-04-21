import base64

import requests


def build_patient_payload(
    mrn,
    room_number,
    patient_name="",
    cpap_pressure="",
    breathing_rate_bpm=None,
    apnea_count=None,
    plot_path="",
):
    payload = {
        "patient_mrn": mrn,
        "room_number": room_number,
    }

    if patient_name != "":
        payload["patient_name"] = patient_name

    has_cpap_calculated_data = (
        breathing_rate_bpm is not None
        and apnea_count is not None
        and plot_path != ""
    )

    if cpap_pressure != "" and has_cpap_calculated_data:
        payload["cpap_pressure"] = int(cpap_pressure)
        payload["breathing_rate_bpm"] = float(breathing_rate_bpm)
        payload["apnea_count"] = int(apnea_count)
        payload["flow_plot_image"] = encode_image_to_base64(plot_path)

    return payload


def encode_image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        encoded_bytes = base64.b64encode(image_file.read())
    return encoded_bytes.decode("utf-8")


def upload_patient_data(server_url, payload):
    response = requests.post(server_url, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()


def get_commanded_pressure(server_url):
    response = requests.get(server_url, timeout=10)
    response.raise_for_status()
    return response.json()
