"""Draft v2 over Z4, kept only to show why v3 exists.

    P1 = (s1 + s2 + s3 + s4) mod 4
    P2 = (s1 + 2 s2 + 3 s3 + s4 + salt) mod 4
"""
import itertools

Q = 4


def encode(data, salt=0):
    s1, s2, s3, s4 = data
    return (s1, s2, s3, s4, (s1 + s2 + s3 + s4) % Q, (s1 + 2 * s2 + 3 * s3 + s4 + salt) % Q)


def codewords(salt=0):
    """All 256 frames for the given salt."""
    return [encode(d, salt) for d in itertools.product(range(Q), repeat=4)]


def _distance(a, b):
    return sum(x != y for x, y in zip(a, b))


def minimum_distance(words):
    """Smallest Hamming distance between two different words."""
    return min(_distance(a, b) for a, b in itertools.combinations(words, 2))
