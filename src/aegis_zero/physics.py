"""Calculations behind the physical figures: optics, water clock, fuel, staffing, solar noon.

These are calculations from stated constants, not field measurements.
"""
import math

EARTH_RADIUS_M = 6_371_000
GRAVITY = 9.81
WATER_DENSITY = 1000
VISCOSITY_MPAS = {0: 1.792, 10: 1.306, 20: 1.002, 30: 0.798}
RESILIENT_CREW = {2: 8, 3: 12}
KM_PER_DEGREE = 111.32
SECONDS_PER_DEGREE_OF_LONGITUDE = 240


def bulge_m(km):
    """Height of the Earth's curvature at the midpoint of a hop of the given length."""
    return (km * 1000) ** 2 / (8 * EARTH_RADIUS_M)


def line_of_sight_km(height_a_m, height_b_m, k=1.0):
    """Line of sight between two heights; k = 7/6 allows for refraction."""
    radius = EARTH_RADIUS_M * k
    return (math.sqrt(2 * radius * height_a_m) + math.sqrt(2 * radius * height_b_m)) / 1000


def refraction_factor(range_km, height_m):
    """Factor k that gives a range between two stations of equal height."""
    return (range_km * 1000 / 2) ** 2 / (2 * height_m * EARTH_RADIUS_M)


def visual_angle_arcmin(spacing_m, distance_km):
    return spacing_m / (distance_km * 1000) * 180 / math.pi * 60


def distance_km(spacing_m, arcmin):
    """Distance at which a spacing subtends the given angle."""
    return spacing_m / math.radians(arcmin / 60) / 1000


def percent_increase(before, after):
    """Percent by which a flow rises when viscosity falls from `before` to `after`."""
    return (before / after - 1) * 100


def drift_minutes_per_hour(before, after):
    return 60 * percent_increase(before, after) / 100


def jet_velocity(head_m):
    """Torricelli: v = sqrt(2 g h)."""
    return math.sqrt(2 * GRAVITY * head_m)


def _orifice_area(diameter_mm):
    return math.pi * (diameter_mm / 2000) ** 2


def flow_litres_per_hour(diameter_mm, head_m, discharge_coefficient):
    return discharge_coefficient * _orifice_area(diameter_mm) * jet_velocity(head_m) * 3600 * 1000


def reynolds(celsius, diameter_mm, head_m):
    """Reynolds number of the jet at one of the tabulated temperatures."""
    viscosity = VISCOSITY_MPAS[celsius] * 1e-3
    return WATER_DENSITY * jet_velocity(head_m) * (diameter_mm / 1000) / viscosity


def hearth_fuel_kg(hearths, kg_per_hour, days):
    return hearths * kg_per_hour * 24 * days


def pilot_plan_kg(kg_per_hour, days, bundles_kg):
    """Pilot brazier for the period plus the bundles used to light hearths."""
    return hearth_fuel_kg(1, kg_per_hour, days) + bundles_kg


def saving_percent(new_kg, old_kg):
    return (1 - new_kg / old_kg) * 100


def minimum_crew(observers, watch_hours=8):
    """People needed to staff every watch of a day with the given observers each."""
    return observers * (24 // watch_hours)


def solar_noon_offset_s(hop_km, latitude_deg):
    """Difference in solar noon between two towers a hop apart east to west."""
    km_per_degree_longitude = KM_PER_DEGREE * math.cos(math.radians(latitude_deg))
    return hop_km / km_per_degree_longitude * SECONDS_PER_DEGREE_OF_LONGITUDE
