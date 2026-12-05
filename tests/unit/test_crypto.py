"""GNFS cost, Shor scaling ratios, MAC forgery bounds."""
import pytest

from aegis_zero import crypto


def test_gnfs_exponent_rsa_2048():
    assert crypto.gnfs_log2_cost(2048) == pytest.approx(116.9, abs=0.05)


def test_gnfs_exponent_rsa_10240():
    assert crypto.gnfs_log2_cost(10240) == pytest.approx(228.4, abs=0.05)


def test_shor_qubit_ratio():
    assert crypto.shor_qubit_ratio(2048, 10240) == pytest.approx(5.0)


def test_shor_gate_ratio_is_cubic():
    assert crypto.shor_gate_ratio(2048, 10240) == pytest.approx(125.0)


def test_scaled_logical_qubits():
    assert round(crypto.scaled_qubits(1399, 2048, 10240)) == 6995


@pytest.mark.parametrize("tag_symbols,fraction,percent", [(2, 1 / 25, 4.0), (3, 1 / 125, 0.8), (4, 1 / 625, 0.16)])
def test_mac_forgery_bound(tag_symbols, fraction, percent):
    assert crypto.forgery_bound(tag_symbols) == pytest.approx(fraction)
    assert crypto.forgery_bound(tag_symbols) * 100 == pytest.approx(percent)


def test_grover_halves_the_key_length():
    assert crypto.grover_security_bits(256) == 128
