"""5-ary symmetric channel: capacity, ceilings, undetected-error probability."""
import math

import pytest

from aegis_zero import channel, code, draft_v2

FULL_V3 = code.weight_enumerator(code.codewords())
FULL_V2 = code.weight_enumerator(draft_v2.codewords())
AUTH_V3 = code.weight_enumerator(code.codewords(), auth_unchanged=True)
AUTH_V2 = code.weight_enumerator(draft_v2.codewords(), auth_unchanged=True)


@pytest.mark.parametrize(
    "p,expected",
    [(0.01, 2.221), (0.05, 1.936), (0.1, 1.653), (0.15, 1.412),
     (0.25, 1.011), (0.35, 0.688), (0.415, 0.513), (0.5, 0.322)],
)
def test_capacity_values(p, expected):
    assert channel.capacity(p) == pytest.approx(expected, abs=0.0005)


def test_capacity_of_noiseless_limit_is_log2_5():
    assert channel.capacity(1e-12) == pytest.approx(math.log2(5), abs=1e-9)


def test_rates_per_mode():
    r1, r2, r3 = (channel.rate(m) for m in (1, 2, 3))
    assert r1 == pytest.approx(1.548, abs=0.0005)
    assert r2 == pytest.approx(0.774, abs=0.0005)
    assert r3 == pytest.approx(0.516, abs=0.0005)


def test_crossings_where_capacity_equals_rate():
    crossings = [channel.crossing(m) for m in (1, 2, 3)]
    assert crossings == pytest.approx([0.1209, 0.3212, 0.4138], abs=0.00005)
    assert [round(c * 100, 1) for c in crossings] == [12.1, 32.1, 41.4]


def test_capacity_at_crossing_equals_rate():
    for m in (1, 2, 3):
        assert channel.capacity(channel.crossing(m)) == pytest.approx(channel.rate(m), abs=1e-9)


def test_capacity_at_mode_ceilings_exceeds_rate():
    for m, ceiling in ((1, 0.10), (2, 0.25), (3, 0.35)):
        assert channel.capacity(ceiling) > channel.rate(m)


def test_capacity_at_half_noise_is_below_mode_3_rate():
    assert channel.capacity(0.5) < channel.rate(3)


def test_message_space():
    assert 625 / 256 == pytest.approx(2.44140625)
    assert channel.bits_per_frame() == pytest.approx(9.2877, abs=0.00005)
    assert channel.bits_per_frame() == pytest.approx(math.log2(625))


@pytest.mark.parametrize(
    "p,v2,v3,ratio",
    [(0.01, 0.006549, 0.0001217, 53.8), (0.02, 0.025725, 0.0009485, 27.1),
     (0.05, 0.152121, 0.0136686, 11.1), (0.10, 0.552662, 0.0951578, 5.8),
     (0.15, 1.123848, 0.2779378, 4.0)],
)
def test_undetected_probability_full_enumerators(p, v2, v3, ratio):
    u2 = channel.undetected_probability(FULL_V2, p, 4) * 100
    u3 = channel.undetected_probability(FULL_V3, p, 5) * 100
    assert u2 == pytest.approx(v2, abs=5e-7)
    assert u3 == pytest.approx(v3, abs=5e-8)
    assert u2 / u3 == pytest.approx(ratio, abs=0.05)


@pytest.mark.parametrize(
    "p,v2,v3,ratio,paper2,paper3",
    [(0.01, 0.0054, 0.000061, 88.9, 0.0054, 0.000061),
     (0.02, 0.0210, 0.000473, 44.5, 0.021, 0.00047),
     (0.05, 0.1208, 0.006788, 17.8, 0.121, 0.0068),
     (0.10, 0.4181, 0.046867, 8.9, 0.418, 0.047),
     (0.15, 0.8087, 0.135534, 6.0, 0.809, 0.136)],
)
def test_silent_corruption_with_auth_symbol_rule(p, v2, v3, ratio, paper2, paper3):
    u2 = channel.undetected_probability(AUTH_V2, p, 4) * 100
    u3 = channel.undetected_probability(AUTH_V3, p, 5) * 100
    assert u2 == pytest.approx(v2, abs=5e-5)
    assert u3 == pytest.approx(v3, abs=5e-7)
    assert u2 / u3 == pytest.approx(ratio, abs=0.05)
    assert u2 == pytest.approx(paper2, abs=0.0006)
    assert u3 == pytest.approx(paper3, abs=0.0006)


@pytest.mark.parametrize(
    "p,expected",
    [(0.01, 0.146), (0.02, 0.569), (0.05, 3.277), (0.10, 11.426), (0.15, 22.352)],
)
def test_two_or_more_errors_in_six_symbols(p, expected):
    assert channel.at_least_two_errors(p) * 100 == pytest.approx(expected, abs=0.0005)
