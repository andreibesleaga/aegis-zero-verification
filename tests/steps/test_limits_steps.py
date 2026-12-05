import pytest
from pytest_bdd import parsers, scenarios, then, when

from aegis_zero import channel, crypto, modes, physics

scenarios("limits.feature")


@pytest.fixture
def trip():
    return {}


@then(parsers.parse("one frame carries {bits:g} bits"))
def frame_bits(bits):
    assert channel.bits_per_frame() == pytest.approx(bits, abs=0.005)


@then(parsers.parse("a frame needs {minutes:g} minutes per hop in mode 1"))
def frame_minutes(minutes):
    assert modes.cycle_minutes(1) == minutes


@when(parsers.parse("the alert crosses {km:d} km with hops of {hop:d} km"))
def crosses(trip, km, hop):
    trip.update(km=km, hop=hop)


@then(parsers.parse("it passes {n:d} hops"))
def passes_hops(trip, n):
    assert modes.hops(trip["km"], trip["hop"]) == n


@then(parsers.parse("it needs at least {hours:g} hours in mode {mode:d}"))
def needs_hours(trip, hours, mode):
    assert modes.latency_hours(trip["km"], trip["hop"], mode) == pytest.approx(hours, abs=0.05)


@then(parsers.parse("an hourly heartbeat uses {percent:d} percent of the hour in mode {mode:d}"))
def heartbeat(percent, mode):
    assert modes.heartbeat_load_percent(mode) == percent


@then(parsers.parse(
    "solar noon differs by about {seconds:d} seconds between towers 14 km apart east to west at 45 degrees north"))
def solar_noon(seconds):
    assert physics.solar_noon_offset_s(14, 45) == pytest.approx(seconds, abs=0.5)


@then(parsers.parse("a tag of {symbols:d} symbols is forged with probability 1/{denominator:d}"))
def forgery(symbols, denominator):
    assert crypto.forgery_bound(symbols) == pytest.approx(1 / denominator)


@then(parsers.parse("factoring a 10240-bit modulus classically costs about 2^{exponent:g} operations"))
def gnfs(exponent):
    assert crypto.gnfs_log2_cost(10240) == pytest.approx(exponent, abs=0.05)


@then("Shor's qubit need grows 5 times and its gate count 125 times")
def shor():
    assert crypto.shor_qubit_ratio(2048, 10240) == pytest.approx(5)
    assert crypto.shor_gate_ratio(2048, 10240) == pytest.approx(125)
