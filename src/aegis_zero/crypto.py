"""GNFS cost exponent, Shor scaling ratios, MAC forgery bounds."""
import math


def gnfs_log2_cost(bits):
    """log2 of exp((64/9)^(1/3) (ln N)^(1/3) (ln ln N)^(2/3)) for a modulus of the given size."""
    ln_n = bits * math.log(2)
    exponent = (64 / 9) ** (1 / 3) * ln_n ** (1 / 3) * math.log(ln_n) ** (2 / 3)
    return exponent / math.log(2)


def shor_qubit_ratio(bits_from, bits_to):
    """Logical qubits grow linearly with the key size."""
    return bits_to / bits_from


def shor_gate_ratio(bits_from, bits_to):
    """The gate count grows with the cube of the key size."""
    return (bits_to / bits_from) ** 3


def scaled_qubits(qubits, bits_from, bits_to):
    return qubits * shor_qubit_ratio(bits_from, bits_to)


def forgery_bound(tag_symbols, field_size=5):
    """Wegman-Carter inner-product MAC over GF(5): forgery probability 1 / 5^t."""
    return 1 / field_size ** tag_symbols


def grover_security_bits(key_bits):
    return key_bits // 2
