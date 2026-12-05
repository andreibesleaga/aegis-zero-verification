"""The eight states of three hearths."""
import pytest

from aegis_zero import hearths


def test_there_are_eight_states_and_no_collision():
    assert len(hearths.STATES) == 8
    assert len(set(hearths.STATES.values())) == 8


def test_every_three_bit_pattern_is_used():
    assert set(hearths.STATES.values()) == {f"{n:03b}" for n in range(8)}


@pytest.mark.parametrize(
    "name,pattern",
    [("QUIET", "000"), ("S0", "100"), ("S1", "010"), ("S2", "001"),
     ("S3", "110"), ("S4", "011"), ("ACK", "101"), ("NACK", "111")],
)
def test_state_patterns(name, pattern):
    assert hearths.pattern(name) == pattern
    assert hearths.name_of(pattern) == name


def test_data_symbol_maps_to_state():
    assert [hearths.data_state(v) for v in range(5)] == ["S0", "S1", "S2", "S3", "S4"]


def test_state_data_value():
    assert hearths.data_value("S3") == 3
    assert hearths.data_value("ACK") is None


@pytest.mark.parametrize(
    "name,expected",
    [("ACK", ["S0", "S2", "NACK"]),
     ("NACK", ["S3", "S4", "ACK"]),
     ("QUIET", ["S0", "S1", "S2"]),
     ("S0", ["QUIET", "S3", "ACK"])],
)
def test_one_hearth_misreadings(name, expected):
    assert hearths.one_hearth_misreadings(name) == expected


def test_distance():
    assert hearths.distance("101", "111") == 1
    assert hearths.distance("000", "111") == 3
