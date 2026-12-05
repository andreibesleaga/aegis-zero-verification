import pytest
from pytest_bdd import parsers, scenarios, then, when

from aegis_zero import physics

scenarios("field.feature")


@pytest.fixture
def clock():
    return {}


@then(parsers.parse("three hearths at 0.4 kg per hour burn {kg:g} kg in 14 days"))
def hearth_fuel(kg):
    assert physics.hearth_fuel_kg(3, 0.4, 14) == pytest.approx(kg)


@then(parsers.parse("a pilot brazier at 0.25 kg per hour burns {kg:g} kg"))
def pilot_fuel(kg):
    assert physics.hearth_fuel_kg(1, 0.25, 14) == pytest.approx(kg)


@then(parsers.parse("the pilot plan with 141 kg of bundles needs {kg:g} kg"))
def plan_fuel(kg):
    assert physics.pilot_plan_kg(0.25, 14, 141) == pytest.approx(kg)


@then(parsers.parse("the saving is {percent:d} percent"))
def saving(percent):
    assert round(physics.saving_percent(225, 403.2)) == percent


@then(parsers.parse("the brazier alone saves {percent:d} percent"))
def brazier_saving(percent):
    assert round(physics.saving_percent(84, 403.2)) == percent


@when("the orifice is 1.5 mm and the head is 25 cm")
def orifice(clock):
    clock.update(diameter=1.5, head=0.25)


@then(parsers.parse("the jet speed is {v:g} m/s"))
def jet_speed(clock, v):
    assert physics.jet_velocity(clock["head"]) == pytest.approx(v, abs=0.005)


@then(parsers.parse("the flow is {q:g} L/h"))
def flow(clock, q):
    assert physics.flow_litres_per_hour(clock["diameter"], clock["head"], 0.61) == pytest.approx(q, abs=0.005)


@then(parsers.parse("the Reynolds number at {celsius:d} C is {re:d}"))
def reynolds(clock, celsius, re):
    assert round(physics.reynolds(celsius, clock["diameter"], clock["head"])) == re


@then(parsers.parse("the Reynolds number at {celsius:d} C is below 2000"))
def reynolds_below(clock, celsius):
    assert physics.reynolds(celsius, clock["diameter"], clock["head"]) < 2000


@then(parsers.parse("the Reynolds number at {celsius:d} C is above 2000"))
def reynolds_above(clock, celsius):
    assert physics.reynolds(celsius, clock["diameter"], clock["head"]) > 2000


@then(parsers.parse("a hop of {km:d} km has a midpoint bulge of {m:g} m"))
def bulge(km, m):
    assert physics.bulge_m(km) == pytest.approx(m, abs=0.005)


@then(parsers.parse("hearths {spacing:d} m apart subtend {arcmin:g} arcminutes at 14 km"))
def subtend(spacing, arcmin):
    assert physics.visual_angle_arcmin(spacing, 14) == pytest.approx(arcmin, abs=0.005)


@then(parsers.parse("a {n:d} times scope shows {low:g} to {high:g} arcminutes"))
def scope(n, low, high):
    assert n * physics.visual_angle_arcmin(4, 14) == pytest.approx(low, abs=0.05)
    assert n * physics.visual_angle_arcmin(6, 14) == pytest.approx(high, abs=0.05)


@then(parsers.parse("two observers on three 8-hour watches need {n:d} people"))
def crew_two(n):
    assert physics.minimum_crew(2) == n


@then(parsers.parse("three observers on three 8-hour watches need {n:d} people"))
def crew_three(n):
    assert physics.minimum_crew(3) == n


@then("a resilient crew is 8 people for two observers and 12 for three")
def crew_resilient():
    assert physics.RESILIENT_CREW == {2: 8, 3: 12}
