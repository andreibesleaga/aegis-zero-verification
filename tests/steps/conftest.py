"""Steps shared by the tower scenarios (receiver and sender)."""
import pytest
from pytest_bdd import given, parsers, then, when

from aegis_zero import arq, code, hearths


def ints(text):
    return tuple(int(x) for x in text.split())


@pytest.fixture
def ctx():
    return {}


@given(parsers.parse("tower B expects authentication symbol {auth:d} and epoch salt {salt:d}"))
def tower_b(ctx, auth, salt):
    ctx.update(auth=auth, salt=salt, receiver=arq.Receiver(salt=salt, auth_symbol=auth), answers=[])


@given(parsers.parse("tower A sends the alert with data {data}"))
def tower_a_alert(ctx, data):
    ctx["sender"] = arq.Sender(salt=ctx["salt"], auth_symbol=ctx["auth"])
    ctx["wire"] = code.encode(ints(data), ctx["salt"])


@given(parsers.re(r"tower B has already accepted (?P<frame>\d( \d)+)$"))
def tower_b_accepted(ctx, frame):
    ctx["receiver"].receive(ints(frame))


def _receive(ctx, frame):
    ctx["received"] = frame
    ctx["decision"] = ctx["receiver"].receive(frame)
    ctx["answers"].append(ctx["decision"].response)


@when(parsers.re(r"tower B receives (?P<frame>\d( \d)+)$"))
def receive_frame(ctx, frame):
    _receive(ctx, ints(frame))


@when(parsers.parse("tower B receives a valid frame with data {data}"))
def receive_valid_frame(ctx, data):
    _receive(ctx, code.encode(ints(data), ctx["salt"]))


@when("tower B receives these frames in turn")
def receive_frames_in_turn(ctx, datatable):
    for (text,) in datatable[1:]:
        _receive(ctx, ints(text))


@then(parsers.re(r"the wire frame is (?P<frame>\d( \d)+)$"))
def wire_frame(ctx, frame):
    assert ctx["wire"] == ints(frame)


@then(parsers.parse("the hearths spell {names}"))
def hearths_spell(ctx, names):
    assert " ".join(hearths.data_state(v) for v in ctx["wire"]) == names


@then(parsers.parse("the syndrome is {z1:d} {z2:d}"))
def syndrome_is(ctx, z1, z2):
    assert code.syndrome(ctx["received"], ctx["salt"]) == (z1, z2)


@then(parsers.parse("tower B rejects the frame as {verdict}"))
def rejects(ctx, verdict):
    assert ctx["decision"].verdict == verdict


@then(parsers.re(r"tower B answers (?P<answer>ACK|NACK)$"))
def answers(ctx, answer):
    assert ctx["decision"].response == answer


@then("tower B sends no answer")
def no_answer(ctx):
    assert ctx["decision"].response is None


@then("tower B does not relay it")
def does_not_relay(ctx):
    assert ctx["decision"].relay is False
    assert ctx["received"] not in ctx["receiver"].relayed


@then(parsers.parse("tower B accepts it as new with sequence {seq:d}"))
def accepts_new(ctx, seq):
    assert ctx["decision"].verdict == "ACCEPT_NEW"
    assert ctx["receiver"].last_seq[0] == seq


@then("tower B relays it to tower C")
def relays(ctx):
    assert ctx["decision"].relay is True
    assert ctx["receiver"].relayed[-1] == ctx["received"]


@then("tower B reports a duplicate")
def duplicate(ctx):
    assert ctx["decision"].verdict == "DUPLICATE"


@then("tower B reports a heartbeat")
def heartbeat(ctx):
    assert ctx["decision"].verdict == "HEARTBEAT"


@then("tower B reports AUTH_FAIL")
def auth_fail(ctx):
    assert ctx["decision"].verdict == "AUTH_FAIL"


@then("tower B quarantines the frame")
def quarantines(ctx):
    assert ctx["decision"].quarantine is True
    assert ctx["received"] in ctx["receiver"].quarantined


@then(parsers.parse("tower C has received {n:d} unique packet"))
def tower_c_packets(ctx, n):
    assert len(set(ctx["receiver"].relayed)) == n == len(ctx["receiver"].relayed)


@then(parsers.parse("the answers in turn are {answers}"))
def answers_in_turn(ctx, answers):
    assert ctx["answers"] == answers.split(", ")


# --- sender ---------------------------------------------------------------

@given(parsers.parse("tower A is in mode {mode:d}"))
def tower_a_mode_given(ctx, mode):
    ctx["sender"] = arq.Sender(salt=2, auth_symbol=1)
    assert ctx["sender"].mode == mode


@when(parsers.re(r"tower A gets the answers (?P<answers>(ACK|NACK|TIMEOUT)( (ACK|NACK|TIMEOUT))*)$"))
def sender_answers(ctx, answers):
    for word in answers.split():
        ctx["sender"].on_response(None if word == "TIMEOUT" else word)


@when(parsers.parse("tower A gets {n:d} NACK answers"))
def sender_many_nacks(ctx, n):
    for _ in range(n):
        ctx["sender"].on_response("NACK")


@then(parsers.parse("tower A is in mode {mode:d}"))
def tower_a_mode_then(ctx, mode):
    assert ctx["sender"].mode == mode


@then(parsers.parse("tower A still uses sequence {seq:d}"))
def tower_a_sequence_unchanged(ctx, seq):
    assert ctx["sender"].seq == seq


@then(parsers.parse("tower A uses sequence {seq:d}"))
def tower_a_sequence(ctx, seq):
    assert ctx["sender"].seq == seq
