"""The 5-ary symmetric channel.

A symbol is received correctly with probability 1 - p; otherwise it is replaced
by one of the four other values, each with probability p / 4.
"""
import math

FRAME_SYMBOLS = 6
DATA_SYMBOLS = 4
BASE_RATE = DATA_SYMBOLS / FRAME_SYMBOLS * math.log2(5)
REPETITION = {1: 1, 2: 2, 3: 3}


def capacity(p):
    """Capacity in bits per symbol: log2(5) - H(p) - p log2(4)."""
    entropy = -p * math.log2(p) - (1 - p) * math.log2(1 - p)
    return math.log2(5) - entropy - p * 2


def rate(mode):
    """Information rate in bits per symbol: 4/6 log2(5) divided by the repetition."""
    return BASE_RATE / REPETITION[mode]


def crossing(mode, iterations=80):
    """Noise level p at which capacity(p) equals the rate of the mode (bisection)."""
    target = rate(mode)
    low, high = 1e-6, 0.79
    for _ in range(iterations):
        mid = (low + high) / 2
        if capacity(mid) > target:
            low = mid
        else:
            high = mid
    return low


def bits_per_frame():
    """log2(625): the four data symbols carry 625 messages."""
    return DATA_SYMBOLS * math.log2(5)


def undetected_probability(enumerator, p, q):
    """Probability that errors turn a frame into a different valid frame.

    enumerator[w] counts the code words of weight w; each non-zero error symbol
    has probability p / (q - 1).
    """
    n = len(enumerator) - 1
    return sum(enumerator[w] * (p / (q - 1)) ** w * (1 - p) ** (n - w) for w in range(1, n + 1))


def at_least_two_errors(p, n=FRAME_SYMBOLS):
    """Probability that at least two of n symbols are in error."""
    return 1 - (1 - p) ** n - n * p * (1 - p) ** (n - 1)
