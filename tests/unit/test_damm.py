"""Damm check digit: the 10x10 table, error enumerations, comparison with EAN-13."""
import pytest

from aegis_zero import damm


def test_table_is_a_latin_square():
    assert damm.is_latin_square()


def test_table_diagonal_is_zero():
    assert all(damm.TABLE[i][i] == 0 for i in range(10))


def test_clerk_procedure_572():
    assert damm.interim_digits([5, 7, 2]) == [9, 7, 4]
    assert damm.check_digit([5, 7, 2]) == 4


def test_572_with_check_digit_is_valid():
    assert damm.is_valid([5, 7, 2, 4])


@pytest.mark.parametrize("wrong", [[5, 9, 2, 4], [7, 5, 2, 4], [5, 7, 4, 2], [5, 7, 2, 3]])
def test_572_errors_are_caught(wrong):
    assert not damm.is_valid(wrong)


def test_single_digit_errors_36000_all_detected():
    assert damm.single_error_counts() == (36000, 0)


def test_adjacent_transpositions_2700_all_detected():
    assert damm.adjacent_swap_counts() == (2700, 0)


def test_phonetic_swaps_over_all_three_digit_numbers():
    assert damm.phonetic_swap_counts() == (480, 22)


def test_phonetic_13_to_19_are_all_detected():
    for a in range(3, 10):
        assert damm.phonetic_swap_counts([a]) == (60, 0)


def test_phonetic_12_20_is_not_always_detected():
    total, undetected = damm.phonetic_swap_counts([2])
    assert (total, undetected) == (60, 22)


@pytest.mark.parametrize("a,bad", [(2, [2])] + [(a, []) for a in range(3, 10)])
def test_phonetic_undetected_interim_states(a, bad):
    assert damm.phonetic_undetected_states(a) == bad


def test_ean13_misses_10_of_90_adjacent_transpositions():
    assert damm.ean13_adjacent_misses() == 10


def test_ean13_misses_are_digits_differing_by_5():
    assert damm.ean13_missed_pairs() == [(a, b) for a in range(10) for b in range(10) if abs(a - b) == 5]
