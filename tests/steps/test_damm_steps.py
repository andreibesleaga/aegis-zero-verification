import pytest
from pytest_bdd import parsers, scenarios, then, when

from aegis_zero import damm

scenarios("damm.feature")


def digits(text):
    return [int(c) for c in text]


@pytest.fixture
def clerk():
    return {}


@when(parsers.parse("the clerk works through {number} starting at row 0"))
def clerk_works(clerk, number):
    clerk["cells"] = damm.interim_digits(digits(number))
    clerk["number"] = number


@then(parsers.parse("the cells read are {cells}"))
def cells_read(clerk, cells):
    assert clerk["cells"] == digits(cells.replace(" ", ""))


@then(parsers.parse("the record is {record}"))
def record_is(clerk, record):
    assert clerk["number"] + str(clerk["cells"][-1]) == record


@then(parsers.parse("the record {record} passes the check"))
def passes(record):
    assert damm.is_valid(digits(record))


@then(parsers.parse("the record {record} fails the check"))
def fails(record):
    assert not damm.is_valid(digits(record))


@then(parsers.parse("{n:d} of {total:d} single-digit errors are detected"))
def single(n, total):
    assert damm.single_error_counts() == (total, total - n)


@then(parsers.parse("{n:d} of {total:d} adjacent swaps are detected"))
def swaps(n, total):
    assert damm.adjacent_swap_counts() == (total, total - n)


@then("the confusions 13 and 30 up to 19 and 90 are all detected")
def phonetic_detected():
    assert all(damm.phonetic_swap_counts([a])[1] == 0 for a in range(3, 10))


@then("the confusion 12 and 20 is not always detected")
def phonetic_not_always():
    assert damm.phonetic_swap_counts([2])[1] > 0


@then(parsers.parse("the EAN-13 check misses {n:d} of the 90 adjacent transpositions of two different digits"))
def ean(n):
    assert damm.ean13_adjacent_misses() == n
    assert len(damm.ean13_missed_pairs()) == n
