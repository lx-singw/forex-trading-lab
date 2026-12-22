"""S28 exact one-sided paired inference on aligned invented daily differences."""

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import lcm
from struct import Struct

from .events import InputError


GENERATOR = "P23-PCG64-XSL-RR-v1"
SEED = 20261221
BLOCKS = (20, 5, 60)
DRAWS = 50_000
SLOTS = 57
ALPHA = Fraction(1, 20)


@dataclass(frozen=True, slots=True)
class Decision:
    id: str
    p: Fraction
    adjusted: Fraction
    rank: int
    threshold: Fraction
    reject: bool


@dataclass(frozen=True, slots=True)
class Result(Decision):
    status: str
    mean: Fraction | None
    low: Fraction | None
    high: Fraction | None
    exceedances: int | None


@dataclass(frozen=True, slots=True)
class Run:
    block: int
    seed: int
    draws: int
    length: int
    generator: str
    index_digest: str
    results: tuple[Result, ...]


def _keys(items):
    # The report layer checks names against the frozen directed register.
    if (type(items) is not dict or len(items) != SLOTS
            or any(type(k) is not str or not k or not k.isascii() or not k.isprintable()
                   for k in items)):
        raise InputError("invalid-inference-slots")
    return sorted(items)


def holm(probabilities: dict[str, Fraction | None]) -> tuple[Decision, ...]:
    """A missing test has p=1 for ordering and adjustment. Keep every slot."""
    p = {}
    for k in _keys(probabilities):
        value = probabilities[k]
        if value is not None and (type(value) not in (int, Fraction) or not 0 <= value <= 1):
            raise InputError("invalid-probability")
        p[k] = Fraction(1 if value is None else value)
    decisions = {}
    rejecting, adjusted = True, Fraction(0)
    for rank, k in enumerate(sorted(p, key=lambda k: (p[k], k)), 1):
        remaining = SLOTS + 1 - rank
        threshold = ALPHA / remaining
        rejecting = rejecting and p[k] <= threshold
        adjusted = min(Fraction(1), max(adjusted, p[k] * remaining))
        decisions[k] = Decision(k, p[k], adjusted, rank, threshold, rejecting)
    return tuple(decisions[k] for k in sorted(decisions))


_MASK = (1 << 64) - 1
_MASK128 = (1 << 128) - 1
_MULT = 0x2360ed051fc65da44385df649fccf645


def _seed(seed):
    """Single-word entropy, four-word pool, eight 32-bit output words."""
    u32 = (1 << 32) - 1
    key = 0x43b0d7e5

    def scramble(value, factor=0x931e8875):
        nonlocal key
        value ^= key
        key = (key * factor) & u32
        value = (value * key) & u32
        return value ^ (value >> 16)

    pool = [scramble(n) for n in (seed, 0, 0, 0)]
    for src in range(4):
        for dest in range(4):
            if src != dest:
                n = (0xca01f9dd * pool[dest] - 0x4973f715 * scramble(pool[src])) & u32
                pool[dest] = n ^ (n >> 16)
    key = 0x8b51f9dd
    words = [scramble(x, 0x58f38ded) for x in pool * 2]
    a, b, c, d = (lo + (hi << 32) for lo, hi in zip(words[::2], words[1::2]))
    start = (a << 64) + b
    inc = ((((c << 64) + d) << 1) | 1) & _MASK128
    return ((inc + start) * _MULT + inc) & _MASK128, inc


def _words(seed):
    """PCG XSL RR 128/64 with post-advance output."""
    state, inc = _seed(seed)
    while True:
        state = (_MULT * state + inc) & _MASK128
        n = ((state >> 64) ^ state) & _MASK
        rotate = state >> 122
        yield ((n >> rotate) | (n << (64 - rotate))) & _MASK


def _uniform(words, size, bound):
    """Unbiased residue on a whole multiple of size, rejecting the excess."""
    x = next(words)
    while x >= bound:
        x = next(words)
    return x % size


def _indices(length, block):
    words = _words(SEED)
    span = 1 << 64
    date_bound = span - span % length
    block_bound = span - span % block
    for _ in range(DRAWS):
        j = _uniform(words, length, date_bound)
        row = [j]
        for _ in range(1, length):
            if _uniform(words, block, block_bound) == 0:
                j = _uniform(words, length, date_bound)
            else:
                j = (j + 1) % length
            row.append(j)
        yield row


def _scaled(values):
    """Lift the whole column to one exact integer grid before resampling."""
    scale = lcm(*(v.denominator for v in values))
    return tuple(v.numerator * (scale // v.denominator) for v in values), scale


def _sample(columns, length, block):
    # Date vectors are generated once per draw, irrespective of the number of
    # available tests. Identical columns can share sums but keep separate slots.
    index_hash = sha256()
    pack = Struct(f"<{length}I").pack
    sums = {v: [] for v in columns}
    for row in _indices(length, block):
        index_hash.update(pack(*row))
        for vector, draws in sums.items():
            draws.append(sum(map(vector.__getitem__, row)))

    estimates = {}
    for vector, draws in sums.items():
        draws.sort()
        # Centering the draw by the observed mean then comparing >= that mean
        # is equivalent to comparing sums at twice the observed sum.
        cut = 2 * sum(vector)
        count = sum(total >= cut for total in draws)
        # Empirical inverse CDF at 2.5% and 97.5% (one-based ceiling ranks).
        estimates[vector] = (count, draws[1249], draws[48749])
    return index_hash.hexdigest(), estimates


def family(columns: dict[str, tuple[Fraction, ...] | None], *, length: int) -> tuple[Run, ...]:
    """57 signed validation columns in common date order, in basis points.

    None retains an unavailable pair. Malformed lengths and approximate amounts
    signal a broken call. The caller separately validates the calendar and costs.
    """
    if type(length) is not int or not 1 <= length < (1 << 32):
        raise InputError("invalid-inference-length")
    prepared = {}
    varying = set()
    for k in _keys(columns):
        values = columns[k]
        if values is None:
            prepared[k] = ("missing", None, None, None)
            continue
        if (type(values) is not tuple or len(values) != length
                or any(type(v) not in (int, Fraction) for v in values)):
            raise InputError("invalid-inference-column")
        vector, scale = _scaled(values)
        divisor = scale * length
        mean = Fraction(sum(vector), divisor)
        if min(vector) == max(vector):
            prepared[k] = ("zero-variance", mean, None, None)
        else:
            prepared[k] = ("tested", mean, vector, divisor)
            varying.add(vector)

    runs = []
    for block in BLOCKS:
        index_hash, estimates = _sample(varying, length, block)
        raw, records = {}, {}
        for k, (status, mean, vector, divisor) in prepared.items():
            if vector is None:
                count = low = high = raw[k] = None
            else:
                count, lower, upper = estimates[vector]
                low, high = Fraction(lower, divisor), Fraction(upper, divisor)
                raw[k] = Fraction(count + 1, DRAWS + 1)
            records[k] = (status, mean, low, high, count)
        results = tuple(Result(d.id, d.p, d.adjusted, d.rank, d.threshold, d.reject,
                               *records[d.id]) for d in holm(raw))
        runs.append(Run(block, SEED, DRAWS, length, GENERATOR, index_hash, results))
    return tuple(runs)
