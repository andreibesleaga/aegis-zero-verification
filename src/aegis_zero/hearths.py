"""Three hearths (H1 H2 H3) give eight states: quiet, five data symbols, ACK, NACK."""

STATES = {
    "QUIET": "000",
    "S0": "100",
    "S1": "010",
    "S2": "001",
    "S3": "110",
    "S4": "011",
    "ACK": "101",
    "NACK": "111",
}


def pattern(name):
    return STATES[name]


def name_of(bits):
    return next(name for name, value in STATES.items() if value == bits)


def data_state(value):
    """State name for a field value 0..4."""
    return "S%d" % value


def data_value(name):
    """Field value of a data state, or None for QUIET, ACK and NACK."""
    return int(name[1]) if name.startswith("S") else None


def distance(a, b):
    """Number of hearths that differ between two patterns."""
    return sum(x != y for x, y in zip(a, b))


def one_hearth_misreadings(name):
    """States reached when exactly one hearth is misread, in table order."""
    return [other for other, bits in STATES.items() if distance(bits, STATES[name]) == 1]
