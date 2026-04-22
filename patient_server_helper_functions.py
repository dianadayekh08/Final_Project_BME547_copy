from datetime import datetime


def process_patient_upload(in_data, patient_collection):
    """Create or update a patient record in MongoDB from a GUI upload.

    This helper function is called in server.py inside the
    upload_patient_data_route function after the upload payload has been
    validated. If the patient MRN is new, it creates a new patient document in
    MongoDB. If the patient already exists, it checks that the room number has
    not changed, updates the patient name if needed, and appends any new CPAP
    measurement to the patient's cpap_data list.

    Args:
        in_data (dict): JSON payload received from the patient-side GUI.
        patient_collection (pymongo.collection.Collection): MongoDB patients
            collection used to store and update patient documents.

    Returns:
        dict: The inserted or updated patient document.

    Raises:
        ValueError: If the uploaded room number does not match the room number
            already stored for the given patient MRN.
    """
    patient_mrn = in_data["patient_mrn"]
    room_number = in_data["room_number"]

    existing_patient = patient_collection.find_one(
        {"patient_mrn": patient_mrn}
    )

    if existing_patient is None:
        new_patient = {
            "patient_mrn": patient_mrn,
            "room_number": room_number,
            "patient_name": in_data.get("patient_name", ""),
            "cpap_data": [],
        }

        if "cpap_pressure" in in_data:
            new_patient["cpap_data"].append(
                {
                    "cpap_pressure": in_data["cpap_pressure"],
                    "breathing_rate_bpm": in_data["breathing_rate_bpm"],
                    "apnea_count": in_data["apnea_count"],
                    "flow_plot_image": in_data["flow_plot_image"],
                    "timestamp": datetime.now().isoformat(),

                }
            )

        patient_collection.insert_one(new_patient)
        return new_patient

    if existing_patient["room_number"] != room_number:
        raise ValueError("Room number cannot be changed for this MRN.")

    if "patient_name" in in_data and in_data["patient_name"] != "":
        patient_collection.update_one(
            {"patient_mrn": patient_mrn},
            {"$set": {"patient_name": in_data["patient_name"]}},
        )

    if "cpap_pressure" in in_data:
        patient_collection.update_one(
            {"patient_mrn": patient_mrn},
            {
                "$push": {
                    "cpap_data": {
                        "cpap_pressure": in_data["cpap_pressure"],
                        "breathing_rate_bpm": in_data["breathing_rate_bpm"],
                        "apnea_count": in_data["apnea_count"],
                        "flow_plot_image": in_data["flow_plot_image"],
                        "timestamp": datetime.now().isoformat(),
                    }
                }
            },
        )

    return patient_collection.find_one({"patient_mrn": patient_mrn})
