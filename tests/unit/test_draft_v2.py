"""Draft v2 over Z4: the superseded draft and its measured defects."""
import itertools

import pytest

from aegis_zero import code, draft_v2


def test_encode_trace_with_salt_2():
    assert draft_v2.encode((0, 1, 0, 1), salt=2) == (0, 1, 0, 1, 2, 1)


def test_encode_parities():
    frame = draft_v2.encode((3, 2, 1, 3), salt=1)
    assert frame[4] == (3 + 2 + 1 + 3) % 4
    assert frame[5] == (3 + 2 * 2 + 3 * 1 + 3 + 1) % 4


def test_codeword_count_is_256():
    assert len(draft_v2.codewords()) == 256


@pytest.mark.parametrize("salt", [0, 2])
def test_minimum_distance_is_2(salt):
    assert draft_v2.minimum_distance(draft_v2.codewords(salt)) == 2


def test_weight_enumerator():
    assert code.weight_enumerator(draft_v2.codewords()) == [1, 0, 6, 40, 69, 96, 44]


def test_weight_enumerator_with_auth_symbol_unchanged():
    assert code.weight_enumerator(draft_v2.codewords(), auth_unchanged=True) == [1, 0, 5, 19, 22, 17, 0]


@pytest.mark.parametrize("salt", [0, 2])
def test_single_errors_all_detected(salt):
    assert code.count_errors(draft_v2.codewords(salt), 4, 1) == (4608, 0)


@pytest.mark.parametrize("salt", [0, 2])
def test_double_errors_1536_of_34560_undetected(salt):
    assert code.count_errors(draft_v2.codewords(salt), 4, 2) == (34560, 1536)


@pytest.mark.parametrize("salt", [0, 2])
def test_adjacent_transpositions_64_of_960_undetected(salt):
    words = draft_v2.codewords(salt)
    assert code.count_swaps(words, [(i, i + 1) for i in range(5)]) == (960, 64)


@pytest.mark.parametrize("salt", [0, 2])
def test_data_swaps_320_of_1152_undetected(salt):
    words = draft_v2.codewords(salt)
    assert code.count_swaps(words, list(itertools.combinations(range(4), 2))) == (1152, 320)


def test_article_percentages():
    assert round(64 / 960 * 100, 2) == 6.67
    assert round(320 / 1152 * 100, 2) == 27.78
    assert round(1536 / 34560 * 100, 2) == 4.44

