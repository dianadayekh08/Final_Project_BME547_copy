import pytest


from patient_api_helper_functions import (
    build_patient_payload,
    encode_image_to_base64,
    get_commanded_pressure,
    upload_patient_data,
)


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
def test_build_patient_payload(
    mrn, room_number, patient_name, expected
):
    result = build_patient_payload(
        mrn=mrn,
        room_number=room_number,
        patient_name=patient_name,
    )
    assert result == expected