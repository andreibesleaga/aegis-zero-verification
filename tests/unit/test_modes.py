"""Timing, rates, latency, heartbeat load and frame success at the mode ceilings."""
import pytest

from aegis_zero import modes


def test_mode_parameters():
    assert [(m.slot, m.guard, m.repetition) for m in modes.MODES.values()] == [
        (30, 15, 1), (60, 30, 2), (120, 60, 3)]
    assert [m.ceiling for m in modes.MODES.values()] == [0.10, 0.25, 0.35]


def test_symbol_time_in_seconds():
    assert [modes.symbol_seconds(n) for n in (1, 2, 3)] == [45, 90, 180]


def test_cycle_minutes():
    assert [modes.cycle_minutes(n) for n in (1, 2, 3)] == [5.25, 19.5, 57.0]


def test_bits_per_minute():
    assert modes.bits_per_minute(1) == pytest.approx(1.769, abs=0.0005)
    assert modes.bits_per_minute(2) == pytest.approx(0.476, abs=0.0005)
    assert modes.bits_per_minute(3) == pytest.approx(0.163, abs=0.0005)


def test_net_payload_bits_per_minute():
    assert modes.net_bits_per_minute(1) == pytest.approx(1.327, abs=0.0005)
    assert modes.net_bits_per_minute(2) == pytest.approx(0.357, abs=0.0005)
    assert modes.net_bits_per_minute(3) == pytest.approx(0.122, abs=0.0005)


def test_hops_for_720_km():
    assert modes.hops(720, 14) == 51
    assert modes.exact_hops(720, 14) == pytest.approx(51.43, abs=0.005)


def test_best_case_latency_hours():
    assert modes.latency_hours(720, 14, 1) == pytest.approx(4.5, abs=0.05)
    assert modes.latency_hours(720, 14, 2) == pytest.approx(16.7, abs=0.05)


def test_latency_at_least_4_5_h_and_16_7_h():
    assert round(modes.latency_hours(720, 14, 1), 1) == 4.5
    assert round(modes.latency_hours(720, 14, 2), 1) == 16.7


def test_heartbeat_load_percent_of_the_hour():
    assert [modes.heartbeat_load_percent(n) for n in (1, 2, 3)] == [9, 32, 95]


def test_majority_of_three_symbol_error():
    assert modes.majority_error(0.35) == pytest.approx(0.282, abs=0.0005)


def _row(name):
    return next(c for c in modes.CEILING_CASES if c.name == name)


@pytest.mark.parametrize(
    "name,p_eff,clean,wrong,share,cycles,minutes",
    [("M1", 0.100, 53.1, 0.05, 0.1, 1.9, 10),
     ("M2", 0.250, 32.4, 0.90, 2.7, 3.0, 59),
     ("M3", 0.350, 21.0, 2.53, 10.8, 4.3, 243),
     ("M3 symbol-majority", 0.282, 13.7, 0.57, 4.0, 7.0, 398)],
)
def test_frame_outcomes_at_the_mode_ceilings(name, p_eff, clean, wrong, share, cycles, minutes):
    case = _row(name)
    out = modes.frame_outcome(case)
    assert case.p_effective == pytest.approx(p_eff, abs=0.0005)
    assert out.clean * 100 == pytest.approx(clean, abs=0.05)
    assert out.wrong * 100 == pytest.approx(wrong, abs=0.005)
    assert out.wrong_share * 100 == pytest.approx(share, abs=0.05)
    assert out.cycles == pytest.approx(cycles, abs=0.05)
    assert round(out.minutes_per_hop) == minutes


def test_ceiling_cases_are_four():
    assert [c.name for c in modes.CEILING_CASES] == ["M1", "M2", "M3", "M3 symbol-majority"]
