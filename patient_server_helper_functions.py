def process_patient_upload(in_data, patient_db):
    patient_mrn = in_data["patient_mrn"]
    room_number = in_data["room_number"]

    existing_patient = patient_db.get(patient_mrn)

    if existing_patient is None:
        patient_db[patient_mrn] = {
            "patient_mrn": patient_mrn,
            "room_number": room_number,
            "patient_name": in_data.get("patient_name", ""),
            "cpap_data": [],
        }

        if "cpap_pressure" in in_data:
            patient_db[patient_mrn]["cpap_data"].append(
                {
                    "cpap_pressure": in_data["cpap_pressure"],
                    "breathing_rate_bpm": in_data["breathing_rate_bpm"],
                    "apnea_count": in_data["apnea_count"],
                    "flow_plot_image": in_data["flow_plot_image"],
                }
            )

        return patient_db[patient_mrn]

    if existing_patient["room_number"] != room_number:
        raise ValueError("Room number cannot be changed for this MRN.")

    if "patient_name" in in_data:
        existing_patient["patient_name"] = in_data["patient_name"]

    if "cpap_pressure" in in_data:
        existing_patient["cpap_data"].append(
            {
                "cpap_pressure": in_data["cpap_pressure"],
                "breathing_rate_bpm": in_data["breathing_rate_bpm"],
                "apnea_count": in_data["apnea_count"],
                "flow_plot_image": in_data["flow_plot_image"],
            }
        )

    return existing_patient
