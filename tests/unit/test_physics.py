"""Optics, water clock, fuel, staffing and solar noon: calculations, not measurements."""
import pytest

from aegis_zero import physics


@pytest.mark.parametrize("km,expected", [(8, 1.26), (12, 2.83), (14, 3.85), (20, 7.85)])
def test_earth_bulge_metres(km, expected):
    assert physics.bulge_m(km) == pytest.approx(expected, abs=0.005)


def test_line_of_sight_two_20_m_stations():
    assert physics.line_of_sight_km(20, 20) == pytest.approx(31.927, abs=0.0005)
    assert physics.line_of_sight_km(20, 20, k=7 / 6) == pytest.approx(34.486, abs=0.0005)


def test_refraction_factor_for_34_2_km():
    assert physics.refraction_factor(34.2, 20) == pytest.approx(1.1474, abs=0.00005)


@pytest.mark.parametrize("spacing,expected", [(4, 0.98), (6, 1.47), (10, 2.46)])
def test_visual_angle_arcminutes_at_14_km(spacing, expected):
    assert physics.visual_angle_arcmin(spacing, 14) == pytest.approx(expected, abs=0.005)


def test_distance_for_10_m_spacing():
    assert physics.distance_km(10, 3) == pytest.approx(11.459, abs=0.0005)
    assert physics.distance_km(10, 5) == pytest.approx(6.875, abs=0.0005)


def test_apparent_separation_through_scopes():
    low, high = physics.visual_angle_arcmin(4, 14), physics.visual_angle_arcmin(6, 14)
    assert (round(10 * low, 1), round(10 * high, 1)) == (9.8, 14.7)
    assert (round(30 * low, 1), round(30 * high, 1)) == (29.5, 44.2)


def test_viscosity_swings():
    assert physics.percent_increase(1.792, 0.798) == pytest.approx(124.56, abs=0.005)
    assert physics.percent_increase(1.3059, 1.0016) == pytest.approx(30.38, abs=0.005)


def test_drift_minutes_per_hour():
    assert physics.drift_minutes_per_hour(1.3059, 1.0016) == pytest.approx(18.2, abs=0.05)


def test_orifice_velocity_and_flow():
    assert physics.jet_velocity(0.25) == pytest.approx(2.2147, abs=0.00005)
    assert physics.flow_litres_per_hour(1.5, 0.25, 0.61) == pytest.approx(8.5946, abs=0.00005)


@pytest.mark.parametrize("celsius,expected", [(0, 1854), (10, 2544), (20, 3315), (30, 4163)])
def test_reynolds_number(celsius, expected):
    assert round(physics.reynolds(celsius, 1.5, 0.25)) == expected


def test_reynolds_below_2000_at_freezing_only():
    assert physics.reynolds(0, 1.5, 0.25) < 2000
    assert physics.reynolds(10, 1.5, 0.25) > 2000


def test_fuel_budget():
    assert physics.hearth_fuel_kg(3, 0.4, 14) == pytest.approx(403.2)
    assert physics.hearth_fuel_kg(1, 0.25, 14) == pytest.approx(84.0)
    assert physics.pilot_plan_kg(0.25, 14, 141) == pytest.approx(225.0)


def test_fuel_saving_percent():
    assert physics.saving_percent(225, 403.2) == pytest.approx(44.196, abs=0.0005)
    assert physics.saving_percent(84, 403.2) == pytest.approx(79.167, abs=0.0005)


def test_minimum_crew():
    assert physics.minimum_crew(2) == 6
    assert physics.minimum_crew(3) == 9
    assert physics.minimum_crew(2, watch_hours=12) == 4


def test_resilient_crew():
    assert physics.RESILIENT_CREW == {2: 8, 3: 12}


def test_one_person_awake_with_three_staff_on_8_hour_watches():
    assert physics.minimum_crew(1) == 3


def test_solar_noon_offset_seconds():
    assert physics.solar_noon_offset_s(14, 45) == pytest.approx(42.686, abs=0.0005)
    assert physics.solar_noon_offset_s(14, 0) < physics.solar_noon_offset_s(14, 60)
