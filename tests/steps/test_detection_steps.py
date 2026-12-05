import itertools

import pytest
from pytest_bdd import given, parsers, scenarios, then

from aegis_zero import code, draft_v2

scenarios("detection.feature")


@pytest.fixture
def words():
    return {"salt": 0}


@given(parsers.parse("the epoch salt is {salt:d}"))
def epoch_salt(words, salt):
    words["salt"] = salt


def _frames(words):
    return code.codewords(words["salt"])


@then(parsers.parse("all {n:d} single-symbol errors are detected"))
def singles(words, n):
    assert code.count_errors(_frames(words), 5, 1) == (n, 0)


@then(parsers.parse("all {n:d} double-symbol errors are detected"))
def doubles(words, n):
    assert code.count_errors(_frames(words), 5, 2) == (n, 0)


@then(parsers.parse("all {n:d} adjacent transpositions are detected"))
def adjacent(words, n):
    assert code.count_swaps(_frames(words), [(i, i + 1) for i in range(5)]) == (n, 0)


@then(parsers.parse("all {n:d} swaps of two data symbols are detected"))
def data_swaps(words, n):
    assert code.count_swaps(_frames(words), list(itertools.combinations(range(4), 2))) == (n, 0)


@then(parsers.parse("the minimum distance is {d:d}"))
def minimum_distance(d):
    assert code.minimum_weight(code.weight_enumerator(code.codewords())) == d


@then(parsers.parse("the Singleton bound is {d:d}"))
def singleton(d):
    assert code.singleton_bound(6, 4) == d


@then(parsers.parse("the sphere size 1 + 6 * 4 equals the {n:d} syndromes"))
def sphere(n):
    assert code.hamming_sphere_size(6, 5) == code.syndrome_count(6, 4, 5) == n


@then(parsers.parse("the printed table corrects {ok:d} of {total:d} single-symbol errors"))
def table_corrects(words, ok, total):
    assert code.published_table_is_correct()
    assert code.single_error_correction_counts(words["salt"]) == (total, ok)


@then(parsers.parse("blind correction leaves wrong data after {wrong:d} of {total:d} double errors"))
def blind(wrong, total):
    assert code.blind_correction_double_errors() == (total, wrong)


@then(parsers.parse("draft v2 misses {missed:d} of {total:d} double errors"))
def v2_doubles(missed, total):
    assert code.count_errors(draft_v2.codewords(), 4, 2) == (total, missed)


@then(parsers.parse("draft v2 misses {missed:d} of {total:d} adjacent transpositions"))
def v2_adjacent(missed, total):
    assert code.count_swaps(draft_v2.codewords(), [(i, i + 1) for i in range(5)]) == (total, missed)


@then(parsers.parse("draft v2 misses {missed:d} of {total:d} swaps of two data symbols"))
def v2_swaps(missed, total):
    pairs = list(itertools.combinations(range(4), 2))
    assert code.count_swaps(draft_v2.codewords(), pairs) == (total, missed)
