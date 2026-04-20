import requests


def build_patient_payload(
    mrn,
    room_number,
    patient_name="",
    cpap_pressure="",
    breathing_rate_bpm=None,
    apnea_count=None,
    plot_path=""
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
        payload["plot_path"] = plot_path

    return payload


def upload_patient_data(server_url, payload):
    response = requests.post(server_url, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()
