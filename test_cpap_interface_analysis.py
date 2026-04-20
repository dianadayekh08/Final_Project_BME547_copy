import os


from cpap_interface_analysis import analyze_cpap_file


def test_analyze_cpap_file():
    """Test analyze_cpap_file with a valid CPAP data file.

    This test verifies that the function reads a CPAP data file, performs the
    required analysis, and returns the values needed by the GUI. It checks
    that the returned dictionary contains the breathing rate, apnea count, and
    plot path, and that the flow-versus-time plot file is created.

    Args:
        None

    Returns:
        None
    """
    result = analyze_cpap_file("patient_01.txt")

    assert isinstance(result, dict)
    assert "breathing_rate_bpm" in result
    assert "apnea_count" in result
    assert "plot_path" in result

    assert isinstance(result["breathing_rate_bpm"], float)
    assert isinstance(result["apnea_count"], int)
    assert result["plot_path"] == "flowrate_vs_time_plot.png"
    assert os.path.exists(result["plot_path"])
