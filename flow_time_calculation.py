import logging
import math


def adc_to_pressure(adc_value):
    """This function converts ADC values to pressure in cmH2O using
    the expression provided in the assignment".

    Args:
        adc_value: ADC reading (float or int).

    Returns:
        Pressure in cmH2O (float).
    """
    return (25.4 / (14745 - 1638)) * (adc_value - 1638)


def venturi_flow_rate(p1, p2):
    """This function computes the magnitude of the venturi volumetric
    flow rate with units in m^3/s. Additionally, pressures are
    provided in cmH2O and converted to Pa internally.

    Args:
        p1: Upstream pressure (cmH2O).
        p2: Constriction pressure (cmH2O).

    Returns:
        Volumetric flow rate Q (m^3/s).
    """
    rho = 1.199  # kg/m^3
    d1 = 15e-3  # converted to m
    d2 = 12e-3  # converted to m
    cmh2o_to_pa = 98.0665

    a1 = math.pi * (d1 / 2) ** 2  # in m^2
    a2 = math.pi * (d2 / 2) ** 2  # in m^2

    p1_pa = p1 * cmh2o_to_pa
    p2_pa = p2 * cmh2o_to_pa
    delta_p = p1_pa - p2_pa

    if delta_p < 0:
        delta_p = 0.0

    denom = (a1 / a2) ** 2 - 1.0

    return a1 * math.sqrt((2.0 / rho) * (delta_p / denom))


def flow_vs_time(filename):
    """Compute flow vs time using Venturi 1 data from the input file.
    It also checks for the sign, to conclude if it is
    an inspiration or expiration by comparing p_ins and p_exp.

    Args:
        filename: Name of the input file.

    Returns:
        A tuple (time_s, flow) where:
            time_s is a list of floats (seconds),
            flow is a list of floats (m^3/s),
            signed (+ inspiration, - expiration).
    """
    from parsedata import parse_file

    data = parse_file(filename)
    time_s = []
    flow = []

    for row in data:
        t, p2_adc, p1_ins_adc, p1_exp_adc, *_ = row
        p2, p1_ins, p1_exp = [
            adc_to_pressure(x) for x in (p2_adc, p1_ins_adc, p1_exp_adc)
        ]

        if p1_ins > p1_exp:
            p1 = p1_ins
            sign = +1.0
        else:
            p1 = p1_exp
            sign = -1.0

        q = venturi_flow_rate(p1, p2)
        flow.append(sign * q)
        time_s.append(float(t))

    return time_s, flow
