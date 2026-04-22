import pytest
from server import app, collection
import os

from monitoring_station_helper_functions import (
    is_valid_pressure,
    acceptable_apnea_count,
    convert_datestring_to_iso_string,
    convert_iso_string_to_datestring,
    encode_file_to_base64,
    load_from_base64,
    load_resized_from_base64
)


os.environ["TESTING"] = "True"


@pytest.mark.parametrize(
    "input_str, expected",
    [
        (
            "April 7, 2026 at 10:30:00.000000 PM",
            "2026-04-07T22:30:00.000000"
        ),
        (
            "January 1, 2020 at 01:00:00.000000 AM",
            "2020-01-01T01:00:00.000000"
        )
    ]
)
def test_convert_datestring_to_iso(input_str, expected):
    assert convert_datestring_to_iso_string(input_str) == expected


@pytest.mark.parametrize(
    "iso_str, expected_substring",
    [
        ("2026-04-07T22:30:00.000000", "April"),
        ("2020-01-01T01:00:00.000000", "January")
    ]
)
def test_convert_iso_to_datestring(iso_str, expected_substring):
    result = convert_iso_string_to_datestring(iso_str)
    assert expected_substring in result


@pytest.mark.parametrize(
    "value, expected",
    [
        (0, True),
        (1, True),
        (2, False),
        (10, False)
    ]
)
def test_acceptable_apnea_count(value, expected):
    assert acceptable_apnea_count(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (4, True),
        (25, True),
        (3, False),
        (26, False),
        ("10", True),
        ("abc", False)
    ]
)
def test_is_valid_pressure(value, expected):
    assert is_valid_pressure(value) == expected
