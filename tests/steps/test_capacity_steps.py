import pytest
from pytest_bdd import parsers, scenarios, then

from aegis_zero import channel, modes

scenarios("capacity.feature")


@then(parsers.parse("mode {mode:d} uses {slot:d} s slots and {guard:d} s guard, repeated {rep:d} times"))
def mode_timing(mode, slot, guard, rep):
    assert tuple(modes.MODES[mode][:3]) == (slot, guard, rep)


@then(parsers.parse("mode {mode:d} has a full ACK cycle of {cycle:g} minutes"))
def mode_cycle(mode, cycle):
    assert modes.cycle_minutes(mode) == cycle


@then(parsers.parse("at noise {percent:d} percent the capacity is {value:g} bits per symbol"))
def capacity_at(percent, value):
    assert channel.capacity(percent / 100) == pytest.approx(value, abs=0.0005)


@then(parsers.parse("capacity equals the rate of mode {mode:d} at noise {percent:g} percent"))
def crossing(mode, percent):
    assert channel.crossing(mode) * 100 == pytest.approx(percent, abs=0.05)


@then("that is below the rate of mode 3")
def below_mode_3():
    assert channel.capacity(0.5) < channel.rate(3)


@pytest.fixture
def seen():
    return {}


def _outcome(case):
    return modes.frame_outcome(next(c for c in modes.CEILING_CASES if c.name == case))


@then(parsers.parse("at the ceiling of {case} a frame is clean {value:g} percent of the time"))
def clean(seen, case, value):
    seen["outcome"] = _outcome(case)
    assert seen["outcome"].clean * 100 == pytest.approx(value, abs=0.05)


@then(parsers.parse("a wrong frame is accepted {value:g} percent of the time"))
def wrong_accepted_percent(seen, value):
    assert seen["outcome"].wrong * 100 == pytest.approx(value, abs=0.005)


@then(parsers.parse("one delivery takes {minutes:d} minutes per hop"))
def minutes_per_hop(seen, minutes):
    assert round(seen["outcome"].minutes_per_hop) == minutes
