from flow_time_calculation import (
    adc_to_pressure,
    venturi_flow_rate,
    flow_vs_time,
)
from metrics_calculation import (
    calculate_duration,
    calculate_breath_times,
    calculate_breaths,
    calculate_breath_rate_bpm,
    calculate_apnea_count,
)

import matplotlib.pyplot as plt


def analyze_cpap_file(filename):
    """Analyze a CPAP data file and prepare results for the GUI.

    This helper function uses the CPAP assignment helper functions to compute
    the metrics required by the GUI. It calculates flow versus time, breathing
    rate in breaths per minute, and apnea count. It also generates and saves a
    flow-versus-time plot so the GUI can display both the calculated values and
    the graph.

    Args:
        filename (str): Path to the CPAP data file to analyze.

    Returns:
        dict: Dictionary containing breathing rate in breaths per minute,
        apnea count, and the file path to the saved flow-versus-time plot.c
    """
    time_s, flow = flow_vs_time(filename)

    duration = calculate_duration(time_s)
    breath_times = calculate_breath_times(time_s, flow)
    breaths = calculate_breaths(breath_times)
    breathing_rate_bpm = calculate_breath_rate_bpm(breaths, duration)
    apnea_count = calculate_apnea_count(breath_times)

    plt.figure(figsize=(7, 5))
    plot_path = "flowrate_vs_time_plot.png"
    plt.figure()
    plt.plot(time_s, flow)
    plt.xlabel("Time (s)")
    plt.ylabel("Flow Rate (m^3/s)")
    plt.title("Flow Rate vs Time Curve")
    plt.savefig(plot_path, bbox_inches="tight", pad_inches=0.3)
    plt.close()

    return {
        "breathing_rate_bpm": breathing_rate_bpm,
        "apnea_count": apnea_count,
        "plot_path": plot_path,
    }
