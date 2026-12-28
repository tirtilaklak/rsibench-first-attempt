"""Count outcomes under the RSIBench training decision in arXiv:2612.41450v1.

Assume 15 tasks with three aligned, valid binary attempts per task. The incumbent
is fixed. An early stop groups all possible completions of the two unused repeats.
The last repeats count possible outcomes and do not represent observations.
"""

from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from math import comb

# Each cell is (number passed in three repeats, first result).
CELLS = ((0, 0), (1, 0), (1, 1), (2, 0), (2, 1), (3, 1))
REASONS = ("stop", "veto", "few", "mean", "accept")
N = 15
B = 36
M = 3 * N


def profiles():
    """Enumerate task histograms compatible with a 36/45 incumbent total."""
    for zero in range(4):
        for one in range(5):
            two = (M - B) - 3 * zero - 2 * one
            three = N - zero - one - two
            for one_first in range(one + 1):
                for two_first in range(two + 1):
                    yield (zero, one - one_first, one_first,
                           two - two_first, two_first, three)


def _tasks(profile):
    profile = tuple(profile)
    if (len(profile) != len(CELLS)
            or any(type(k) is not int or k < 0 for k in profile)
            or sum(profile) != N
            or sum(k * cell[0] for k, cell in zip(profile, CELLS)) != B):
        raise ValueError("Expected six integer cell counts for 15 tasks and 36 passes")
    # Start with the most common cell to share work between profiles.
    return tuple(cell for k, cell in reversed(list(zip(profile, CELLS)))
                 for _ in range(k))


@lru_cache(maxsize=128)
def _counts_by_state(tasks):
    """State tracks total passes, improved tasks, severe loss and first losses.

    The last two candidate attempts contribute 0, 1 or 2 passes in 1, 2 or 1
    ways. Capping improvements at 2 and first losses at 3 preserves every test.
    """
    if not tasks:
        return {(0, 0, False, 0): 1}
    before, first = tasks[-1]
    out = defaultdict(int)
    for (total, gains, veto, losses), ways in _counts_by_state(tasks[:-1]).items():
        for after, hit in CELLS:
            key = (total + after,
                   min(2, gains + (after > before)),
                   veto or (before == 3 and after <= 1),
                   min(3, losses + (first > hit)))
            out[key] += ways * (2 if after - hit == 1 else 1)
    return dict(out)


def counts(profile, screen=True):
    """Return counts[reason][s] over the 2**45 full candidate matrices.

    The reason order follows the December 2026 direct controller. Disabling
    screening keeps the three final tests and all 45 attempts unchanged.
    """
    if type(screen) is not bool:
        raise ValueError("screen must be boolean")
    bins = {reason: [0] * (M + 1) for reason in REASONS}
    for (s, gains, veto, losses), ways in _counts_by_state(_tasks(profile)).items():
        if screen and losses >= 3:
            reason = "stop"
        elif veto:
            reason = "veto"
        elif gains < 2:
            reason = "few"
        elif s <= B:
            reason = "mean"
        else:
            reason = "accept"
        bins[reason][s] += ways
    return {r: tuple(row) for r, row in bins.items()}


def probabilities(profile, p):
    """Exact probabilities when each candidate attempt passes independently with p.

    'lost' is the probability of a stop that would pass all final tests under
    the same outcome matrix. 'reject26' requires independent proposals with the
    same p and a single unchanged incumbent throughout the rejection sequence.
    """
    if isinstance(p, (str, Fraction)) or type(p) is int:
        p = Fraction(p)
    else:
        raise TypeError("Use a decimal string or Fraction for p")
    if not 0 <= p <= 1:
        raise ValueError("p must be in [0,1]")
    a, b = p.numerator, p.denominator
    weight = [a**s * (b - a)**(M - s) for s in range(M + 1)]

    def mass(row):
        return Fraction(sum(n * w for n, w in zip(row, weight)), b**M)

    profile = tuple(profile)
    out = {r: mass(row) for r, row in counts(profile).items()}
    out["unscreened"] = mass(counts(profile, screen=False)["accept"])
    out["lost"] = out["unscreened"] - out["accept"]
    out["only_mean"] = mass([comb(M, s) if s > B else 0 for s in range(M + 1)])
    out["reject26"] = (1 - out["accept"])**26
    return out
