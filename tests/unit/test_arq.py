"""Stop-and-wait sender and receiver (runbooks B and C) and the seeded Monte Carlo runs."""
import random

import pytest

from aegis_zero import arq, code

SALT = 2
AUTH = 1
GOOD = (0, 1, 0, 1, 2, 3)


def make_receiver():
    return arq.Receiver(salt=SALT, auth_symbol=AUTH)


# --- receiver (runbook C) ---------------------------------------------------

def test_parity_failure_sends_nack_and_does_not_relay():
    d = make_receiver().receive((0, 1, 0, 2, 2, 3))
    assert (d.verdict, d.response, d.relay, d.quarantine) == ("PARITY_FAIL", "NACK", False, False)


def test_swapped_frame_is_rejected():
    d = make_receiver().receive((1, 1, 0, 0, 2, 3))
    assert d.verdict == "PARITY_FAIL" and d.response == "NACK"


def test_clean_new_frame_is_accepted_acked_and_relayed():
    r = make_receiver()
    d = r.receive(GOOD)
    assert (d.verdict, d.response, d.relay, d.quarantine) == ("ACCEPT_NEW", "ACK", True, False)
    assert r.last_seq == {0: 0}
    assert r.relayed == [GOOD]


def test_duplicate_is_acked_again_and_not_relayed():
    r = make_receiver()
    r.receive(GOOD)
    d = r.receive(GOOD)
    assert (d.verdict, d.response, d.relay) == ("DUPLICATE", "ACK", False)
    assert len(r.relayed) == 1


def test_next_sequence_number_is_new():
    r = make_receiver()
    r.receive(GOOD)
    d = r.receive(code.encode((1, 1, 0, 1), SALT))
    assert d.verdict == "ACCEPT_NEW"
    assert r.last_seq == {0: 1}
    assert len(r.relayed) == 2


def test_directions_have_separate_sequence_numbers():
    r = make_receiver()
    r.receive(GOOD)
    d = r.receive(code.encode((2, 1, 0, 1), SALT))
    assert d.verdict == "ACCEPT_NEW"
    assert r.last_seq == {0: 0, 1: 0}


def test_wrong_auth_symbol_is_quarantined_without_ack_or_relay():
    r = make_receiver()
    d = r.receive(code.encode((0, 3, 0, 1), SALT))
    assert (d.verdict, d.response, d.relay, d.quarantine) == ("AUTH_FAIL", None, False, True)
    assert r.quarantined == [code.encode((0, 3, 0, 1), SALT)]
    assert r.relayed == [] and r.last_seq == {}


def test_parity_is_checked_before_auth():
    d = make_receiver().receive((0, 3, 0, 1, 0, 0))
    assert d.verdict == "PARITY_FAIL"


def test_heartbeat_is_acked_not_relayed_and_keeps_sequence():
    r = make_receiver()
    r.receive(GOOD)
    d = r.receive(code.encode((4, 1, 0, 0), SALT))
    assert (d.verdict, d.response, d.relay) == ("HEARTBEAT", "ACK", False)
    assert r.last_seq == {0: 0}


# --- sender (runbook B) -----------------------------------------------------

def test_sender_starts_in_mode_1_with_sequence_0():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH)
    assert (s.mode, s.seq) == (1, 0)


def test_sender_builds_the_canonical_frame():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH)
    assert s.frame(priority=0, detail=1) == GOOD


def test_sender_uses_direction_in_symbol_one():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH, direction=1)
    assert s.frame(0, 1)[0] == 2


def test_ack_flips_the_sequence_bit():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH)
    assert s.on_response("ACK") == "DELIVERED"
    assert s.seq == 1
    s.on_response("ACK")
    assert s.seq == 0


def test_nack_keeps_the_sequence_bit_and_retries():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH)
    assert s.on_response("NACK") == "RETRY"
    assert s.seq == 0


def test_three_failures_step_down_one_mode():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH)
    assert [s.on_response(r) for r in ("NACK", None, "NACK")] == ["RETRY", "RETRY", "STEP_DOWN"]
    assert s.mode == 2
    assert [s.on_response("NACK") for _ in range(3)][-1] == "STEP_DOWN"
    assert s.mode == 3


def test_mode_3_is_the_lowest_step():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH)
    for _ in range(9):
        s.on_response("NACK")
    assert s.mode == 3
    assert s.on_response("NACK") == "RETRY"


def test_an_ack_resets_the_failure_count():
    s = arq.Sender(salt=SALT, auth_symbol=AUTH)
    s.on_response("NACK")
    s.on_response("NACK")
    s.on_response("ACK")
    s.on_response("NACK")
    s.on_response("NACK")
    assert s.mode == 1


def test_fresh_frame_after_ack_uses_new_sequence_in_receiver():
    s, r = arq.Sender(salt=SALT, auth_symbol=AUTH), make_receiver()
    first = r.receive(s.frame(0, 1))
    s.on_response(first.response)
    second = r.receive(s.frame(0, 2))
    assert (first.verdict, second.verdict) == ("ACCEPT_NEW", "ACCEPT_NEW")


# --- the worked trace end to end -------------------------------------------

def test_canonical_worked_trace():
    s, r = arq.Sender(salt=SALT, auth_symbol=AUTH), make_receiver()
    frame = s.frame(priority=0, detail=1)
    assert frame == GOOD
    attempt1 = r.receive((0, 1, 0, 2, 2, 3))
    assert attempt1.response == "NACK" and code.syndrome((0, 1, 0, 2, 2, 3), SALT) == (1, 4)
    assert s.on_response(attempt1.response) == "RETRY"
    audit = r.receive((1, 1, 0, 0, 2, 3))
    assert audit.response == "NACK" and code.syndrome((1, 1, 0, 0, 2, 3), SALT) == (0, 2)
    attempt2 = r.receive(frame)
    assert attempt2.verdict == "ACCEPT_NEW" and attempt2.relay
    attempt3 = r.receive(frame)
    assert attempt3.verdict == "DUPLICATE" and attempt3.response == "ACK" and not attempt3.relay
    assert len(r.relayed) == 1


# --- Monte Carlo ------------------------------------------------------------

def test_simulation_is_reproducible_for_a_seed():
    a = arq.simulate(0.05, "arq", 2000, random.Random(1))
    b = arq.simulate(0.05, "arq", 2000, random.Random(1))
    assert a == b


def test_simulation_counts_add_up():
    r = arq.simulate(0.10, "fec", 3000, random.Random(3))
    assert r.clean + r.silent + r.undelivered == pytest.approx(100.0)


def test_zero_noise_delivers_everything_in_one_attempt():
    r = arq.simulate(0.0, "arq", 500, random.Random(4), ack_loss=0.0)
    assert (r.clean, r.silent, r.undelivered, r.attempts) == (100.0, 0.0, 0.0, 1.0)


def test_fec_never_leaves_a_frame_undelivered():
    assert arq.simulate(0.15, "fec", 3000, random.Random(5)).undelivered == 0.0


def test_auth_rule_never_increases_silent_corruption_count():
    plain = arq.simulate(0.10, "fec", 4000, random.Random(6))
    ruled = arq.simulate(0.10, "fec", 4000, random.Random(6), auth_rule=True)
    assert ruled.silent <= plain.silent


# --- the seeded runs whose output is recorded in the results file -----------

CASES_ALL = [(p, m) for p in (0.02, 0.05, 0.10, 0.15) for m in ("arq", "fec")]
CASES_ARTICLE = [(0.02, "arq"), (0.02, "fec"), (0.05, "arq"), (0.05, "fec"),
                 (0.10, "arq"), (0.10, "fec"), (0.15, "arq"), (0.15, "fec")]

# (p, mode): clean %, silent %, undelivered %, mean attempts -- seed 20261204, 200000 messages each
PLAIN_RUN = {
    (0.02, "arq"): (99.98, 0.0005, 0.02, 1.26), (0.02, "fec"): (99.45, 0.5475, 0.00, 1.11),
    (0.05, "arq"): (99.50, 0.0185, 0.48, 1.49), (0.05, "fec"): (96.76, 3.2420, 0.00, 1.11),
    (0.10, "arq"): (95.03, 0.1795, 4.79, 1.93), (0.10, "fec"): (88.53, 11.4675, 0.00, 1.11),
    (0.15, "arq"): (84.61, 0.6275, 14.76, 2.38), (0.15, "fec"): (77.51, 22.4900, 0.00, 1.11),
}
# seed 7, 300000 messages each, auth-symbol rule: clean %, silent %, mean attempts
AUTH_RUN = {
    (0.02, "arq"): (99.99, 0.0000, 1.25), (0.02, "fec"): (99.73, 0.2727, 1.11),
    (0.05, "arq"): (99.51, 0.0077, 1.49), (0.05, "fec"): (98.30, 1.6950, 1.13),
    (0.10, "arq"): (95.08, 0.0877, 1.94), (0.10, "fec"): (94.09, 5.9060, 1.18),
    (0.15, "arq"): (84.89, 0.2913, 2.38), (0.15, "fec"): (87.70, 12.2860, 1.25),
}
# the article's table (10,000-message runs): clean %, silent %, mean attempts
ARTICLE_TABLE = {
    (0.02, "arq"): (99.98, 0.0, 1.25), (0.02, "fec"): (99.65, 0.35, 1.11),
    (0.05, "arq"): (99.44, 0.0, 1.50), (0.05, "fec"): (98.39, 1.61, 1.13),
    (0.10, "arq"): (95.06, 0.11, 1.94), (0.10, "fec"): (94.27, 5.73, 1.18),
    (0.15, "arq"): (85.58, 0.32, 2.36), (0.15, "fec"): (87.60, 12.38, 1.26),
}


@pytest.fixture(scope="module")
def plain_run():
    return dict(zip(CASES_ALL, arq.simulate_sequence(20261204, CASES_ALL, 200_000)))


@pytest.fixture(scope="module")
def auth_run():
    return dict(zip(CASES_ARTICLE, arq.simulate_sequence(7, CASES_ARTICLE, 300_000, auth_rule=True)))


@pytest.mark.parametrize("case", CASES_ALL)
def test_seeded_run_without_auth_rule(plain_run, case):
    clean, silent, undelivered, attempts = PLAIN_RUN[case]
    got = plain_run[case]
    assert got.clean == pytest.approx(clean, abs=0.005)
    assert got.silent == pytest.approx(silent, abs=0.00005)
    assert got.undelivered == pytest.approx(undelivered, abs=0.005)
    assert got.attempts == pytest.approx(attempts, abs=0.005)


@pytest.mark.parametrize("case", CASES_ARTICLE)
def test_seeded_run_with_auth_rule(auth_run, case):
    clean, silent, attempts = AUTH_RUN[case]
    got = auth_run[case]
    assert got.clean == pytest.approx(clean, abs=0.005)
    assert got.silent == pytest.approx(silent, abs=0.00005)
    assert got.attempts == pytest.approx(attempts, abs=0.005)


@pytest.mark.parametrize("case", CASES_ARTICLE)
def test_seeded_run_agrees_loosely_with_the_article_table(auth_run, case):
    clean, silent, attempts = ARTICLE_TABLE[case]
    got = auth_run[case]
    assert got.clean == pytest.approx(clean, abs=1.0)
    assert got.silent == pytest.approx(silent, abs=0.5)
    assert got.attempts == pytest.approx(attempts, abs=0.05)
