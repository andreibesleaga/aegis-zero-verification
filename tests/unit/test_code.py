"""GF(5) [6,4,3] code: encoding, syndromes, correction, exhaustive enumerations."""
import itertools

import pytest

from aegis_zero import code


def test_encode_canonical_trace_frame():
    assert code.encode((0, 1, 0, 1), salt=2) == (0, 1, 0, 1, 2, 3)


def test_encode_parities_follow_the_definitions():
    frame = code.encode((3, 4, 2, 1), salt=1)
    assert frame[4] == (3 + 4 + 2 + 1) % 5
    assert frame[5] == (3 + 2 * 4 + 3 * 2 + 4 * 1 + 1) % 5


def test_syndrome_of_every_codeword_is_zero():
    assert all(code.syndrome(c) == (0, 0) for c in code.codewords())


def test_syndrome_wind_flip_and_swap_from_the_worked_trace():
    assert code.syndrome((0, 1, 0, 2, 2, 3), salt=2) == (1, 4)
    assert code.syndrome((1, 1, 0, 0, 2, 3), salt=2) == (0, 2)


def test_is_valid():
    assert code.is_valid((0, 1, 0, 1, 2, 3), salt=2)
    assert not code.is_valid((0, 1, 0, 2, 2, 3), salt=2)


def test_codeword_count_is_625():
    assert len(code.codewords()) == 625
    assert len(set(code.codewords())) == 625


def test_weight_enumerator():
    assert code.weight_enumerator(code.codewords()) == [1, 0, 0, 80, 120, 264, 160]


def test_weight_enumerator_with_auth_symbol_unchanged():
    assert code.weight_enumerator(code.codewords(), auth_unchanged=True) == [1, 0, 0, 40, 40, 44, 0]


def test_minimum_distance_is_3():
    assert code.minimum_weight(code.weight_enumerator(code.codewords())) == 3


def test_bounds():
    assert code.singleton_bound(6, 4) == 3
    assert code.hamming_sphere_size(6, 5) == 25
    assert code.syndrome_count(6, 4, 5) == 25


@pytest.mark.parametrize("salt", [0, 2])
def test_every_single_error_is_detected(salt):
    words = code.codewords(salt)
    assert code.count_errors(words, 5, 1) == (15000, 0)


@pytest.mark.parametrize("salt", [0, 2])
def test_every_double_error_is_detected(salt):
    words = code.codewords(salt)
    assert code.count_errors(words, 5, 2) == (150000, 0)


@pytest.mark.parametrize("salt", [0, 2])
def test_transpositions_all_detected(salt):
    words = code.codewords(salt)
    adjacent_all = [(i, i + 1) for i in range(5)]
    adjacent_data = [(0, 1), (1, 2), (2, 3)]
    data_swaps = list(itertools.combinations(range(4), 2))
    all_swaps = list(itertools.combinations(range(6), 2))
    assert code.count_swaps(words, adjacent_all) == (2500, 0)
    assert code.count_swaps(words, adjacent_data) == (1500, 0)
    assert code.count_swaps(words, data_swaps) == (3000, 0)
    assert code.count_swaps(words, all_swaps) == (7500, 0)


def test_correct_leaves_a_valid_frame_alone():
    frame = (0, 1, 0, 1, 2, 3)
    assert code.correct(frame, salt=2) == frame


def test_correct_fixes_each_parity_symbol():
    assert code.correct((0, 1, 0, 1, 4, 3), salt=2) == (0, 1, 0, 1, 2, 3)
    assert code.correct((0, 1, 0, 1, 2, 0), salt=2) == (0, 1, 0, 1, 2, 3)


def test_correct_does_not_modify_its_argument():
    frame = [0, 1, 0, 2, 2, 3]
    code.correct(frame, salt=2)
    assert frame == [0, 1, 0, 2, 2, 3]


@pytest.mark.parametrize("salt", [0, 2])
def test_single_error_correction_exhaustive(salt):
    assert code.single_error_correction_counts(salt) == (15000, 15000)


def test_correction_table_entries():
    table = code.correction_table()
    assert table[0][0] == "VALID"
    assert table[0][3] == "Fix P2"
    assert table[3][0] == "Fix P1"
    assert table[2][1] == "Fix S3"


def test_published_table_matches_the_code():
    assert code.published_table_is_correct()


def test_published_table_rows_as_printed():
    printed = {
        1: ["S1", "S2", "S3", "S4"],
        2: ["S3", "S1", "S4", "S2"],
        3: ["S2", "S4", "S1", "S3"],
        4: ["S4", "S3", "S2", "S1"],
    }
    for z1, row in printed.items():
        assert [code.correction_table()[z1][z2] for z2 in range(1, 5)] == ["Fix " + s for s in row]


def test_blind_correction_turns_every_double_error_into_a_wrong_frame():
    assert code.blind_correction_double_errors() == (12000, 12000)


def test_blind_correction_sample_size_is_a_parameter():
    assert code.blind_correction_double_errors(sample=1) == (240, 240)


def test_a_wrong_table_is_detected(monkeypatch):
    wrong = code.correction_table()
    wrong[1][1] = "Fix S4"
    monkeypatch.setattr(code, "correction_table", lambda: wrong)
    assert not code.published_table_is_correct()
