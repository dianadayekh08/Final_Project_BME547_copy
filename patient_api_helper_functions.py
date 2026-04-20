import requests


def upload_patient_data(server_url, payload):
    response = requests.post(server_url, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()