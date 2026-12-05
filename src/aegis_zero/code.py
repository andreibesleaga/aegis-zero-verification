"""The AEGIS-ZERO v3 code: a linear [6,4,3] code over GF(5).

A frame is six symbols (s1, s2, s3, s4, P1, P2) with
    P1 = (s1 + s2 + s3 + s4) mod 5
    P2 = (s1 + 2 s2 + 3 s3 + 4 s4 + salt) mod 5
where salt (0 to 4) is the epoch salt.
"""
import itertools

Q = 5
N = 6
K = 4
DATA = 4
INVERSE = {1: 1, 2: 3, 3: 2, 4: 4}


def encode(data, salt=0):
    """Return the six-symbol frame for four data symbols."""
    s1, s2, s3, s4 = data
    p1 = (s1 + s2 + s3 + s4) % Q
    p2 = (s1 + 2 * s2 + 3 * s3 + 4 * s4 + salt) % Q
    return (s1, s2, s3, s4, p1, p2)


def syndrome(frame, salt=0):
    """Return (z1, z2); a frame is valid exactly when both are zero."""
    s1, s2, s3, s4, p1, p2 = frame
    z1 = (s1 + s2 + s3 + s4 - p1) % Q
    z2 = (s1 + 2 * s2 + 3 * s3 + 4 * s4 + salt - p2) % Q
    return (z1, z2)


def is_valid(frame, salt=0):
    return syndrome(frame, salt) == (0, 0)


def codewords(salt=0):
    """All 625 frames for the given salt."""
    return [encode(d, salt) for d in itertools.product(range(Q), repeat=DATA)]


def weight_enumerator(words, auth_unchanged=False):
    """A[w] = number of words with w non-zero symbols (w = 0..6).

    With auth_unchanged=True only words whose auth symbol s2 is zero are
    counted: those are the differences that leave s2 unchanged.
    """
    counts = [0] * (N + 1)
    for word in words:
        if auth_unchanged and word[1] != 0:
            continue
        counts[sum(1 for x in word if x)] += 1
    return counts


def minimum_weight(enumerator):
    """Smallest w >= 1 with a non-zero count."""
    return min(w for w in range(1, len(enumerator)) if enumerator[w])


def singleton_bound(n, k):
    return n - k + 1


def hamming_sphere_size(n, q):
    """Words within distance 1 of a given word: 1 + n (q - 1)."""
    return 1 + n * (q - 1)


def syndrome_count(n, k, q):
    return q ** (n - k)


def _apply_errors(word, positions, errors, q):
    changed = list(word)
    for pos, err in zip(positions, errors):
        changed[pos] = (changed[pos] + err) % q
    return tuple(changed)


def count_errors(words, q, weight, n=N):
    """Apply every error pattern of the given weight to every word.

    Returns (patterns tried, patterns that land on another valid word).
    """
    valid = set(words)
    total = undetected = 0
    for word in words:
        for positions in itertools.combinations(range(n), weight):
            for errors in itertools.product(range(1, q), repeat=weight):
                total += 1
                undetected += _apply_errors(word, positions, errors, q) in valid
    return total, undetected


def count_swaps(words, pairs):
    """Swap each position pair where the symbols differ.

    Returns (swaps tried, swaps that land on a valid word).
    """
    valid = set(words)
    total = undetected = 0
    for word in words:
        for i, j in pairs:
            if word[i] == word[j]:
                continue
            swapped = list(word)
            swapped[i], swapped[j] = swapped[j], swapped[i]
            total += 1
            undetected += tuple(swapped) in valid
    return total, undetected


def _error_location(z1, z2):
    """Data position (0 to 3) of a single data error with syndrome (z1, z2)."""
    return (z2 * INVERSE[z1]) % Q - 1


def correct(frame, salt=0):
    """Blind single-error correction by the 5x5 table; returns a new tuple."""
    z1, z2 = syndrome(frame, salt)
    fixed = list(frame)
    if z1 == 0:
        fixed[5] = (fixed[5] + z2) % Q
    elif z2 == 0:
        fixed[4] = (fixed[4] + z1) % Q
    else:
        pos = _error_location(z1, z2)
        fixed[pos] = (fixed[pos] - z1) % Q
    return tuple(fixed)


def single_error_correction_counts(salt=0):
    """Return (single errors tried, single errors corrected exactly)."""
    total = ok = 0
    for word in codewords(salt):
        for pos in range(N):
            for err in range(1, Q):
                received = _apply_errors(word, (pos,), (err,), Q)
                total += 1
                ok += correct(received, salt) == word
    return total, ok


def _table_entry(z1, z2):
    if z1 == 0 and z2 == 0:
        return "VALID"
    if z1 == 0:
        return "Fix P2"
    if z2 == 0:
        return "Fix P1"
    return "Fix S%d" % (_error_location(z1, z2) + 1)


def correction_table():
    """The printed 5x5 table: table[z1][z2]."""
    return [[_table_entry(z1, z2) for z2 in range(Q)] for z1 in range(Q)]


def published_table_is_correct():
    """Check the table by applying it to every single error."""
    table = correction_table()
    for word in codewords():
        for pos in range(N):
            for err in range(1, Q):
                received = _apply_errors(word, (pos,), (err,), Q)
                z1, z2 = syndrome(received)
                if table[z1][z2] != _expected_label(pos):
                    return False
    return True


def _expected_label(pos):
    return "Fix P1" if pos == 4 else "Fix P2" if pos == 5 else "Fix S%d" % (pos + 1)


def blind_correction_double_errors(sample=50):
    """Apply blind correction to double errors on the first `sample` words.

    Returns (double errors tried, those that leave wrong data after correction).
    """
    total = wrong = 0
    for word in codewords()[:sample]:
        for positions in itertools.combinations(range(N), 2):
            for errors in itertools.product(range(1, Q), repeat=2):
                received = _apply_errors(word, positions, errors, Q)
                total += 1
                wrong += correct(received)[:DATA] != word[:DATA]
    return total, wrong

