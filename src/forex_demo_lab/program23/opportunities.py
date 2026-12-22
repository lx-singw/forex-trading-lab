"""Compare two settled books on explicitly shared origins in one synthetic cell."""

from dataclasses import dataclass
from fractions import Fraction

from .events import InputError


@dataclass(frozen=True, slots=True)
class Settlement:
    """Keep a filled scratch distinct from a documented abstention."""

    key: str
    reason: str
    filled: bool
    net: Fraction

    def __post_init__(self):
        if (type(self.key) is not str or not self.key or type(self.reason) is not str
                or not self.reason or type(self.filled) is not bool
                or type(self.net) is not Fraction or not self.filled and self.net):
            raise InputError("invalid-opportunity-settlement")


@dataclass(frozen=True, slots=True)
class Book:
    rows: tuple[Settlement, ...]

    def __post_init__(self):
        if (type(self.rows) is not tuple or any(type(r) is not Settlement for r in self.rows)
                or len({r.key for r in self.rows}) != len(self.rows)):
            raise InputError("invalid-opportunity-book")

    @property
    def net(self):
        return sum((r.net for r in self.rows), Fraction())

    @property
    def fills(self):
        return sum(r.filled for r in self.rows)

    @property
    def per_parent(self):
        return self.net / len(self.rows) if self.rows else None

    @property
    def per_fill(self):
        return self.net / self.fills if self.fills else None

    @property
    def win_fraction(self):
        return Fraction(sum(r.net > 0 for r in self.rows), self.fills) if self.fills else None


@dataclass(frozen=True, slots=True)
class Comparison:
    """Retain one row per parent in left-book order. Differences are right minus left."""

    left: Book
    right: Book

    def __post_init__(self):
        if tuple(r.key for r in self.left.rows) != tuple(r.key for r in self.right.rows):
            raise InputError("unmatched-opportunities")

    @property
    def contributions(self):
        return tuple(b.net - a.net for a, b in zip(self.left.rows, self.right.rows, strict=True))

    @property
    def counts(self):
        both = sum(a.filled and b.filled for a, b in zip(self.left.rows, self.right.rows, strict=True))
        left, right = self.left.fills, self.right.fills
        return {"both": both, "left-only": left - both, "right-only": right - both,
                "neither": len(self.left.rows) - left - right + both}

    @property
    def overlap(self):
        counts = self.counts
        union = len(self.left.rows) - counts["neither"]
        return Fraction(counts["both"], union) if union else None

    @property
    def joint_difference(self):
        pairs = zip(self.left.rows, self.right.rows, strict=True)
        return sum((b.net - a.net for a, b in pairs if a.filled and b.filled), Fraction())


def compare(left, right) -> Comparison:
    """Use after verifying common input, profile, parent population and settlement."""
    a, b = Book(tuple(left)), Book(tuple(right))
    by_key = {r.key: r for r in b.rows}
    if {r.key for r in a.rows} != by_key.keys():
        raise InputError("unmatched-opportunities")
    return Comparison(a, Book(tuple(by_key[r.key] for r in a.rows)))
