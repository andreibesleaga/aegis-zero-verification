"""Damm check digit (order 10) with the article's 10x10 table."""

TABLE = [
    [0, 3, 1, 7, 5, 9, 8, 6, 4, 2],
    [7, 0, 9, 2, 1, 5, 4, 8, 6, 3],
    [4, 2, 0, 6, 8, 7, 1, 3, 5, 9],
    [1, 7, 5, 0, 9, 8, 3, 4, 2, 6],
    [6, 1, 2, 3, 0, 4, 5, 9, 7, 8],
    [3, 6, 7, 4, 2, 0, 9, 5, 8, 1],
    [5, 8, 6, 9, 7, 2, 0, 1, 3, 4],
    [8, 9, 4, 5, 3, 6, 2, 0, 1, 7],
    [9, 4, 3, 8, 6, 1, 7, 2, 0, 5],
    [2, 5, 8, 1, 4, 3, 6, 7, 9, 0],
]
DIGITS = range(10)


def is_latin_square():
    rows = all(sorted(row) == list(DIGITS) for row in TABLE)
    columns = all(sorted(TABLE[r][c] for r in DIGITS) == list(DIGITS) for c in DIGITS)
    return rows and columns


def interim_digits(digits):
    """The cells the clerk reads: start at row 0, jump to the row named by each cell."""
    cells, row = [], 0
    for digit in digits:
        row = TABLE[row][digit]
        cells.append(row)
    return cells


def check_digit(digits):
    return interim_digits(digits)[-1] if digits else 0


def is_valid(digits):
    """A number with its check digit appended ends on 0."""
    return check_digit(digits) == 0


def _three_digit_records():
    for n in range(1000):
        payload = [n // 100, n // 10 % 10, n % 10]
        yield payload + [check_digit(payload)]


def single_error_counts():
    """Every single-digit substitution in every 3-digit record with check digit."""
    total = undetected = 0
    for record in _three_digit_records():
        for pos in range(4):
            for digit in DIGITS:
                if digit != record[pos]:
                    changed = record[:pos] + [digit] + record[pos + 1:]
                    total += 1
                    undetected += is_valid(changed)
    return total, undetected


def adjacent_swap_counts():
    total = undetected = 0
    for record in _three_digit_records():
        for pos in range(3):
            if record[pos] != record[pos + 1]:
                swapped = record[:]
                swapped[pos], swapped[pos + 1] = swapped[pos + 1], swapped[pos]
                total += 1
                undetected += is_valid(swapped)
    return total, undetected


def phonetic_swap_counts(second_digits=range(2, 10)):
    """Replace "1a" by "a0" and "a0" by "1a" in each record (12 and 20, 13 and 30 ... 19 and 90)."""
    total = undetected = 0
    for record in _three_digit_records():
        for pos in range(3):
            for a in second_digits:
                for before, after in (((1, a), (a, 0)), ((a, 0), (1, a))):
                    if (record[pos], record[pos + 1]) == before:
                        changed = record[:pos] + list(after) + record[pos + 2:]
                        total += 1
                        undetected += is_valid(changed)
    return total, undetected


def phonetic_undetected_states(a):
    """Interim states i from which 1a and a0 lead to the same state (error not seen)."""
    return [i for i in DIGITS if TABLE[TABLE[i][1]][a] == TABLE[TABLE[i][a]][0]]


def ean13_missed_pairs():
    """Digit pairs whose adjacent swap leaves an EAN-13 check sum unchanged (weights 1 and 3)."""
    return [(a, b) for a in DIGITS for b in DIGITS if a != b and (a + 3 * b) % 10 == (b + 3 * a) % 10]


def ean13_adjacent_misses():
    return len(ean13_missed_pairs())
