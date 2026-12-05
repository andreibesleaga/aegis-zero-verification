from pytest_bdd import parsers, scenarios, then

from aegis_zero import hearths

scenarios("hearths.feature")


@then("there are 8 distinct hearth patterns")
def eight_patterns():
    assert len(set(hearths.STATES.values())) == 8


@then("every combination of three hearths is used")
def all_combinations():
    assert set(hearths.STATES.values()) == {f"{n:03b}" for n in range(8)}


@then(parsers.parse("the state {state} shows {pattern}"))
def state_pattern(state, pattern):
    assert hearths.pattern(state) == pattern


@then(parsers.parse("misreading one hearth of {state} gives {others}"))
def misreadings(state, others):
    assert " ".join(hearths.one_hearth_misreadings(state)) == others
