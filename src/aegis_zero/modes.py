"""Operating modes 1 to 3: timing, rates, latency, heartbeat load, frame success.

Convention for the latency figures: the number of hops is the distance divided
by the hop length, not rounded (720 / 14 = 51.43 hops); `hops` gives the
rounded count (51) that the article quotes.
"""
from collections import namedtuple

from . import code
from .channel import DATA_SYMBOLS, FRAME_SYMBOLS, bits_per_frame


Mode = namedtuple("Mode", "slot guard repetition ceiling")
MODES = {
    1: Mode(slot=30, guard=15, repetition=1, ceiling=0.10),
    2: Mode(slot=60, guard=30, repetition=2, ceiling=0.25),
    3: Mode(slot=120, guard=60, repetition=3, ceiling=0.35),
}


def symbol_seconds(mode):
    m = MODES[mode]
    return m.slot + m.guard


def cycle_minutes(mode):
    """A full ACK cycle: six data symbols repeated, plus one ACK slot."""
    seconds = FRAME_SYMBOLS * MODES[mode].repetition * symbol_seconds(mode) + symbol_seconds(mode)
    return seconds / 60


def bits_per_minute(mode):
    return bits_per_frame() / cycle_minutes(mode)


def net_bits_per_minute(mode):
    """Three payload symbols (the fourth is the epoch authentication symbol)."""
    return (DATA_SYMBOLS - 1) * (bits_per_frame() / DATA_SYMBOLS) / cycle_minutes(mode)


def exact_hops(distance_km, hop_km):
    return distance_km / hop_km


def hops(distance_km, hop_km):
    return round(exact_hops(distance_km, hop_km))


def latency_hours(distance_km, hop_km, mode):
    """Best case: one ACK cycle per hop, no retransmission."""
    return exact_hops(distance_km, hop_km) * cycle_minutes(mode) / 60


def heartbeat_load_percent(mode):
    """Share of one hour that one heartbeat cycle occupies on a link."""
    return round(cycle_minutes(mode) / 60 * 100)


def majority_error(p):
    """Error probability of one symbol sent three times and decided by majority."""
    correct = (1 - p) ** 3 + 3 * (1 - p) ** 2 * p
    return 1 - correct


Case = namedtuple("Case", "name p_raw p_effective copies cycle")
Outcome = namedtuple("Outcome", "clean wrong wrong_share cycles minutes_per_hop")

CEILING_CASES = [
    Case("M1", 0.10, 0.10, 1, cycle_minutes(1)),
    Case("M2", 0.25, 0.25, 2, cycle_minutes(2)),
    Case("M3", 0.35, 0.35, 3, cycle_minutes(3)),
    Case("M3 symbol-majority", 0.35, majority_error(0.35), 1, cycle_minutes(3)),
]


def _frame_probabilities(p):
    """(clean, wrong frame accepted) for one frame at symbol error rate p."""
    weights = code.weight_enumerator(code.codewords(), auth_unchanged=True)
    clean = (1 - p) ** FRAME_SYMBOLS
    wrong = sum(weights[w] * (p / 4) ** w * (1 - p) ** (FRAME_SYMBOLS - w)
                for w in range(3, FRAME_SYMBOLS + 1))
    return clean, wrong


def frame_outcome(case):
    """Frame success at the ceiling; a frame sent `copies` times counts once if any copy is accepted."""
    clean, wrong = _frame_probabilities(case.p_effective)
    clean_any = 1 - (1 - clean) ** case.copies
    wrong_any = 1 - (1 - wrong) ** case.copies
    accepted = clean_any + wrong_any
    return Outcome(clean_any, wrong_any, wrong_any / accepted, 1 / accepted, case.cycle / accepted)
