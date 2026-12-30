"""Sensitivity of nine full-rule wins to pass rates and dependence, offline."""
import csv
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import continuation
from reproduce import HIST


@lru_cache(None)
def paired(sizes, hits):
    """Count winning sets of failed tasks when both new attempts agree."""
    ways = {(0, 0): 1}
    limit = (sum(hits) - 7) // 2  # first + 30 - 2*failures >= 37
    for old, (n, h) in enumerate(zip(sizes, hits)):
        for first in (1,) * h + (0,) * (n-h):
            nxt = Counter()
            for (misses, gains), count in ways.items():
                for fail in (0, 1):
                    total = first + 2 * (1-fail)
                    if misses + fail > limit or (old == 3 and total < 2):
                        continue
                    nxt[misses + fail, min(2, gains + (total > old))] += count
            ways = nxt
    return tuple(ways.get((d, 2), 0) for d in range(3))


def bounds(pool, trials, pct):
    """The incumbent stays fixed across proposals. Only placements can differ."""
    weight = [pct**(trials-d) * (100-pct)**d for d in range(5)]
    values = {c: sum(x*w for x, w in zip(c, weight))
              for groups in pool for choices in groups.values() for c in choices}
    for choose in (min, max):
        best = choose(sum(HIST[m] * choose(values[c] for c in rows[m]) for m in HIST)
                      for rows in pool)
        yield Fraction(best, 100**trials)


def rows():
    independent, agree = [], []
    for profile, group in continuation.options(HIST).items():
        sizes, _ = continuation.inventory(profile)
        independent.append({m: {c for c, _ in pairs} for m, pairs in group.items()})
        agree.append({m: {paired(sizes, x) for _, x in pairs} for m, pairs in group.items()})
    for pct in range(101):
        yield (pct, *bounds(independent, 30, pct), *bounds(agree, 15, pct))


def main():
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['p_percent', 'independent_low', 'independent_high',
                  'agree_low', 'agree_high'])
    for pct, *results in rows():
        out.writerow([pct, *(format(float(a), '.12g') for a in results)])


if __name__ == '__main__':
    main()
