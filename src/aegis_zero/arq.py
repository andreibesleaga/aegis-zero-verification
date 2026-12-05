"""Stop-and-wait ARQ: sender (runbook B), receiver (runbook C) and the Monte Carlo model.

Frame symbols: s1 = direction and sequence (0 = A to B seq 0, 1 = A to B seq 1,
2 = B to A seq 0, 3 = B to A seq 1, 4 = heartbeat), s2 = epoch authentication
symbol, s3 = priority class, s4 = detail code, then the two parities.
"""
import random
from collections import namedtuple

from . import code

ACK = "ACK"
NACK = "NACK"
HEARTBEAT_SYMBOL = 4
FAILURES_BEFORE_STEP_DOWN = 3
LOWEST_MODE = 3

Decision = namedtuple("Decision", "verdict response relay quarantine")


class Receiver:
    """Runbook C: dual-observer reception with idempotent relay."""

    def __init__(self, salt, auth_symbol):
        self.salt = salt
        self.auth_symbol = auth_symbol
        self.last_seq = {}
        self.relayed = []
        self.quarantined = []

    def receive(self, frame):
        frame = tuple(frame)
        if not code.is_valid(frame, self.salt):
            return Decision("PARITY_FAIL", NACK, False, False)
        if frame[1] != self.auth_symbol:
            self.quarantined.append(frame)
            return Decision("AUTH_FAIL", None, False, True)
        if frame[0] == HEARTBEAT_SYMBOL:
            return Decision("HEARTBEAT", ACK, False, False)
        return self._sequenced(frame)

    def _sequenced(self, frame):
        direction, seq = divmod(frame[0], 2)
        if self.last_seq.get(direction) == seq:
            return Decision("DUPLICATE", ACK, False, False)
        self.last_seq[direction] = seq
        self.relayed.append(frame)
        return Decision("ACCEPT_NEW", ACK, True, False)


class Sender:
    """Runbook B: flip the sequence bit only on ACK; step down after three failures."""

    def __init__(self, salt, auth_symbol, direction=0):
        self.salt = salt
        self.auth_symbol = auth_symbol
        self.direction = direction
        self.mode = 1
        self.seq = 0
        self.failures = 0

    def frame(self, priority, detail):
        data = (2 * self.direction + self.seq, self.auth_symbol, priority, detail)
        return code.encode(data, self.salt)

    def on_response(self, response):
        """Handle ACK, NACK or None (timeout); returns DELIVERED, RETRY or STEP_DOWN."""
        if response == ACK:
            self.seq = 1 - self.seq
            self.failures = 0
            return "DELIVERED"
        self.failures += 1
        if self.failures < FAILURES_BEFORE_STEP_DOWN:
            return "RETRY"
        self.failures = 0
        return self._step_down()

    def _step_down(self):
        if self.mode >= LOWEST_MODE:
            return "RETRY"
        self.mode += 1
        return "STEP_DOWN"


SimResult = namedtuple("SimResult", "clean silent undelivered attempts")


def _noisy(frame, p, rng):
    return [(x + rng.randrange(1, code.Q)) % code.Q if rng.random() < p else x for x in frame]


def _decode(received, mode):
    """Return the symbols to accept, or None when the frame is rejected."""
    if code.is_valid(received):
        return received
    if mode == "arq":
        return None
    return list(code.correct(received))


def _deliver(data, p, mode, rng, max_attempts, ack_loss, auth_rule):
    """One message: returns (delivered data or None, attempts used)."""
    frame = code.encode(data)
    delivered, attempts = None, 0
    while attempts < max_attempts:
        attempts += 1
        accepted = _decode(_noisy(frame, p, rng), mode)
        if accepted is None or (auth_rule and accepted[1] != frame[1]):
            continue
        if delivered is None:
            delivered = tuple(accepted[:code.DATA])
        if rng.random() >= ack_loss:
            break
    return delivered, attempts


def simulate(p, mode, trials, rng, max_attempts=4, ack_loss=0.10, auth_rule=False):
    """Seeded Monte Carlo of stop-and-wait over the 5-ary symmetric channel.

    mode "arq" rejects any frame whose syndrome is not zero; mode "fec" applies
    blind single-error correction first. With auth_rule=True a frame whose auth
    symbol s2 changed is also rejected (a silent corruption must keep s2).
    Returns percentages of messages delivered correctly, delivered wrongly
    (silent corruption) and not delivered, and the mean number of attempts.
    """
    clean = silent = total_attempts = 0
    for _ in range(trials):
        data = tuple(rng.randrange(code.Q) for _ in range(code.DATA))
        delivered, attempts = _deliver(data, p, mode, rng, max_attempts, ack_loss, auth_rule)
        total_attempts += attempts
        if delivered == data:
            clean += 1
        elif delivered is not None:
            silent += 1
    undelivered = trials - clean - silent
    scale = 100 / trials
    return SimResult(clean * scale, silent * scale, undelivered * scale, total_attempts / trials)


def simulate_sequence(seed, cases, trials, auth_rule=False):
    """Run the cases one after another on a single seeded generator."""
    rng = random.Random(seed)
    return [simulate(p, mode, trials, rng, auth_rule=auth_rule) for p, mode in cases]
