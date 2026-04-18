from flow_time_calculation import (
    adc_to_pressure, 
    venturi_flow_rate, 
    flow_vs_time)
from metrics_calculation import (
    calculate_duration,
    calculate_breath_times,
    calculate_breaths,
    calculate_breath_rate_bpm,
    calculate_apnea_count,
)

def analyze_cpap_file(filename):
    time_s, flow = flow_vs_time(filename)

    duration = calculate_duration(time_s)
    breath_times = calculate_breath_times(time_s, flow)
    breaths = calculate_breaths(breath_times)
    breathing_rate_bpm = calculate_breath_rate_bpm(breaths, duration)
    apnea_count = calculate_apnea_count(breath_times)

    return {
        "breathing_rate_bpm": breathing_rate_bpm,
        "apnea_count": apnea_count,
        "time_s": time_s,
        "flow": flow,
    }