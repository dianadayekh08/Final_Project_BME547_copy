from flow_time_calculation import (
    adc_to_pressure,
    venturi_flow_rate,
    flow_vs_time,
)
import logging


def calculate_duration(time_s):
    """
    Calculate the total duration of the dataset in seconds.

    Duration is defined as the difference between the last and
    first time values.

    Args:
        time_s (list of float): Time values in seconds.

    Returns:
        float: Total duration in seconds. Returns 0.0 if fewer
        than two time points are provided.
    """
    if len(time_s) < 2:
        return 0.0
    return float(time_s[-1] - time_s[0])


def calculate_breath_times(time_s, flow):
    """
    Identify breath times based on positive local peaks in flow.

    A breath is defined as a significant positive peak in the
    volumetric flow signal (i.e., flow[i] > 0 and greater than
    its immediate neighbors).

    Args:
        time_s (list of float): Time values in seconds.
        flow (list of float): Flow values corresponding to time_s.

    Returns:
        list of float: Times at which inhalation peaks occur.
    """
    breath_times = []

    for i in range(1, len(flow) - 1):
        if (
            flow[i] > 0
            and flow[i] > flow[i - 1]
            and flow[i] > flow[i + 1]
        ):
            breath_times.append(time_s[i])

    return breath_times


def calculate_breaths(breath_times):
    """
    Count the total number of breaths by using len and the return
    value of the helper function from above.

    Args:
        breath_times (list of float): Times at which breaths occur.

    Returns:
        int: Number of breaths detected.
    """
    return len(breath_times)


def calculate_breath_rate_bpm(breaths, duration):
    """
    Calculate the average breathing rate in breaths per minute by
    calculating number of breaths/duration multiplied by 60.

    Args:
        breaths (int): Number of breaths detected.
        duration (float): Total duration in seconds.

    Returns:
        float: Breathing rate in breaths per minute.
        Returns 0.0 if duration is zero or negative.
    """
    if duration <= 0:
        return 0.0
    return (breaths / duration) * 60.0


def calculate_apnea_count(breath_times):
    """
    Count apnea events based on time between breaths.
    The function looks for a gap greater than 10 seconds
    between consecutive breath times and that results in one count.

    Args:
        breath_times (list of float): Times at which breaths occur.

    Returns:
        int: Number of apnea events detected.
    """
    apnea_count = 0

    for i in range(1, len(breath_times)):
        if breath_times[i] - breath_times[i - 1] > 10:
            apnea_count += 1

    return apnea_count


def calculate_leakage(time_s, flow):
    """
    Calculate total net leakage using trapezoidal integration.

    Leakage is computed as the total net flow through Venturi 1.
    If more flow goes to the patient than returns, the difference
    represents volume lost due to mask leakage.

    If the computed leakage is negative, a warning is logged.

    Args:
        time_s (list of float): Time values in seconds.
        flow (list of float): Flow values corresponding to time_s.

    Returns:
        float: Total net leakage volume.
        Returns 0.0 if fewer than two time points are provided.
    """
    if len(time_s) < 2:
        return 0.0

    leakage = 0.0

    for i in range(1, len(time_s)):
        dt = time_s[i] - time_s[i - 1]
        avg_flow = (flow[i] + flow[i - 1]) / 2.0
        leakage += avg_flow * dt

    if leakage < 0:
        logging.warning("Leakage value is negative.")

    return float(leakage)
