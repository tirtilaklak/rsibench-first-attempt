"""Cross-check continuation bounds by enumerating possible miss positions.

Only 0 through 4 misses in the 30 future attempts can permit a strict win.
One bit identifies one subset of missed positions. Intersections retain
completions that satisfy several requirements at once.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb

from rule import CELLS, profiles


# Table 13 multiplicity of each stopped first-repeat score (out of 15).
MULTIPLICITY = {8: 1, 9: 4, 10: 2, 11: 2}


def _build(h):
    """For each task, sets where at least 0, 1, 2 or 3 future attempts pass."""
    size = comb(30, h)
    slots = [bytearray((size + 7) // 8) for _ in range(30)]
    for j, misses in enumerate(combinations(range(30), h)):
        for t in misses:
            slots[t][j // 8] |= 1 << (j % 8)
    bits = [int.from_bytes(x, "little") for x in slots]
    full = (1 << size) - 1
    thresholds = tuple((full, full ^ (a & b), full ^ (a | b), 0)
                       for a, b in zip(bits[::2], bits[1::2]))
    return full, thresholds


SETS = [_build(h) for h in range(5)]


@lru_cache(None)
def survival(cells, m):
    """Count acceptable completions for h=0,...,m-7 missed future attempts.

    The eight task cells are indexed by 2*b+y for incumbent total b and
    candidate first result y. A candidate with m first successes and h future
    misses has m+30-h total successes and needs at least 37.
    """
    result = []
    for full, masks in SETS[:m - 6]:
        one = two = veto = 0
        k = 0
        for j, n in enumerate(cells):
            b, y = divmod(j, 2)
            for _ in range(n):
                thresholds = masks[k]
                # Requiring more than 2 future passes is impossible.
                gain = thresholds[min(3, b + 1 - y)]
                two |= one & gain
                one |= gain
                if b == 3:
                    veto |= full ^ thresholds[2 - y]
                k += 1
        if k != 15:
            raise ValueError("Expected 15 tasks")
        result.append(bin(two & ~veto).count("1"))
    return tuple(result)


def layouts(profile):
    """Enumerate candidate first hits within the six fixed incumbent bins."""
    for hits in product(*(range(i + 1) for i in profile)):
        m = sum(hits)
        if m not in MULTIPLICITY:
            continue
        if sum((n - k) * f for n, k, (_, f) in zip(profile, hits, CELLS)) < 3:
            continue
        group = [0] * 8
        for n, k, (b, _) in zip(profile, hits, CELLS):
            group[2 * b + 1] += k
            group[2 * b] += n - k
        yield m, hits, survival(tuple(group), m)


def frontiers():
    """Find sharp envelopes over a single incumbent shared across nine stops.

    Each proposed row extremum must be attained by one first-repeat layout
    for every h simultaneously. At the second stage, keep any incumbent
    whose sum is undominated in at least one direction. All weights are
    nonnegative, so discarding dominated sums leaves the envelopes intact.
    """
    sums = {min: set(), max: set()}
    raw = collapsed = 0
    for profile in profiles():
        vectors = {m: set() for m in MULTIPLICITY}
        placements = set()
        for m, hits, coeff in layouts(profile):
            raw += 1
            placements.add((hits[0], hits[1] + hits[2], hits[3] + hits[4], hits[5]))
            vectors[m].add(coeff)
        collapsed += len(placements)
        for direction in sums:
            total = [0] * 5
            for m, n in MULTIPLICITY.items():
                edge = tuple(map(direction, zip(*vectors[m])))
                if edge not in vectors[m]:
                    raise ArithmeticError("Coefficient bound is unattainable")
                for h, c in enumerate(edge):
                    total[h] += n * c
            sums[direction].add(tuple(total))

    def pareto(direction):
        rows = sums[direction]
        return sorted(a for a in rows if not any(
            b != a and all(direction(i, j) == j for i, j in zip(a, b))
            for b in rows))

    return raw, collapsed, pareto(min), pareto(max)


def expectation(coeff, p):
    """Sum the contributions of 0 through 4 future misses."""
    return sum(c * p**(30 - h) * (1 - p)**h for h, c in enumerate(coeff))


if __name__ == "__main__":
    raw, collapsed, lower, upper = frontiers()
    print("Placements by six and four bins", raw, collapsed)
    print("Undominated lower sums", lower)
    print("Undominated upper sums", upper)
    for perc in (70, 80, 85, 90, 95):
        p = Fraction(perc, 100)
        lo = min(expectation(c, p) for c in lower)
        hi = max(expectation(c, p) for c in upper)
        print(f"{perc}%  {float(lo):.12f}  {float(hi):.12f}")
