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
    """Build the JSON payload sent from the patient GUI to the server.

    This helper function creates the dictionary of patient information to be
    uploaded to the server. It always includes the patient medical record
    number and room number. It includes the patient name only if one was
    entered. If both a CPAP pressure and CPAP calculated data are available,
    it also includes the CPAP pressure, breathing rate, apnea count, and the
    base64-encoded flow plot image.

    Args:
        mrn (str): Patient medical record number entered in the GUI.
        room_number (str): Patient room number entered in the GUI.
        patient_name (str): Patient name entered in the GUI.
            Defaults to "".
        cpap_pressure (str): CPAP pressure entered in the GUI.
            Defaults to "".
        breathing_rate_bpm (float or None): Calculated breathing
            rate in breaths per minute. Defaults to None.
        apnea_count (int or None): Calculated number of apnea
            events. Defaults to None.
        plot_path (str): Path to the saved CPAP flow plot image.
            Defaults to "".

    Returns:
        dict: Dictionary containing the patient data to upload to the server.
    """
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
    """Encode an image file as a base64 string.

    This helper function opens an image file in binary mode, reads its
    contents, encodes those contents into base64, and returns the encoded
    value as a UTF-8 string so it can be included in a JSON payload.

    Args:
        image_path (str): Path to the image file that should be encoded.

    Returns:
        str: Base64-encoded string representation of the image file.
    """
    with open(image_path, "rb") as image_file:
        encoded_bytes = base64.b64encode(image_file.read())
    return encoded_bytes.decode("utf-8")


def upload_patient_data(server_url, payload):
    """Send patient data to the server from the patient-side GUI.

    This helper function is called in patient_side_gui.py inside the
    upload_to_server method. It sends the patient payload to the given server
    URL as JSON using a POST request. It raises an exception if the request
    fails and returns the server's JSON response if the upload is successful.

    Args:
        server_url (str): URL of the server route that receives patient data.
        payload (dict): Dictionary of patient data to upload.

    Returns:
        dict: JSON response returned by the server.
    """
    response = requests.post(server_url, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()


def get_commanded_pressure(server_url):
    """Request the latest commanded CPAP pressure for the patient GUI.

    This helper function is called in patient_side_gui.py inside the
    poll_for_commanded_pressure method. It sends a GET request to the given
    server URL and returns the JSON response containing the latest commanded
    CPAP pressure from the server.

    Args:
        server_url (str): URL of the server route used to retrieve the latest
            commanded CPAP pressure.

    Returns:
        dict: JSON response returned by the server.
    """
    response = requests.get(server_url, timeout=10)
    response.raise_for_status()
    return response.json()
