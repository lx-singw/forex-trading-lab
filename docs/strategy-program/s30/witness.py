"""Independent CL-A worked example, in mills. No simulator dependencies."""

from fractions import Fraction


def split_trace(observations, confirmation):
    """All rows, including warmup. Amounts are dollars at the interface."""
    schedule = {
        3000: (22, 110999, (), 22, 0, 770, -3630),
        4000: (0, None, (11,), 11, 21120, 385, 20515),
        5000: (0, None, (11,), 0, -10780, 385, 0),
    }
    seen = []
    cash = 10_000_000
    for n, (stamp, observed) in enumerate(observations, 1):
        t = stamp - confirmation
        if t in schedule:
            seen.append(t)
        entered, protect, exits, held, gross, fee, mark = schedule.get(
            t, (0, None, (), 0, 0, 0, 0))
        cash += gross - fee
        expected = (n, entered, protect, exits, held, 22 if t == 2101 else 0,
                    110999 if held else None, Fraction(gross, 1000), Fraction(fee, 1000),
                    0, Fraction(cash, 1000), Fraction(cash + mark, 1000))
        if observed != expected:
            raise ValueError(f"CL-A event {n} at {t}: {observed} vs {expected}")
    if seen != [3000, 4000, 5000] or cash != 10_008_800:
        raise ValueError("CL-A incomplete")
    return cash
