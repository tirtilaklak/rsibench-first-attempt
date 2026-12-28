"""Exact counterfactual checks for the revised paper, using no model calls.

Condition on the same ordered first results as the main analysis. The first
two calculations change the dependence of the missing attempts. The third
changes the rule entirely. None estimates how the historical trials ran.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product

import compatible
import continuation
from reproduce import HIST, STOPPED
from source import check

RATE = F(4, 5)


def final(b, first, future):
    """Apply final conditions to two ordered sets of 15 additional trials."""
    total = tuple(y + future[i] + future[i+15] for i, y in enumerate(first))
    return (sum(total) > sum(b)
            and sum(c > old for c, old in zip(total, b)) >= 2
            and all(old < 3 or c >= 2 for c, old in zip(total, b)))


def expand(sizes, hits):
    b = tuple(i for i, n in enumerate(sizes) for _ in range(n))
    y = tuple(bit for n, h in zip(sizes, hits) for bit in (1,)*h+(0,)*(n-h))
    return b, y


@lru_cache(None)
def identical_pair(sizes, hits):
    """Each task's two new results agree. Draw tasks independently."""
    b, y = expand(sizes, hits)
    num = 0
    for d in range((sum(y)-7)//2+1):
        # Any larger failed subset would leave fewer than 37 total hits.
        for failed in combinations(range(15), d):
            suffix = tuple(int(i not in failed) for i in range(15))*2
            if final(b, y, suffix):
                num += 4**(15-d)
    return F(num, 5**15)


def paired_bounds(pool):
    low, high = [], []
    for profile, rows in pool.items():
        sizes = continuation.inventory(profile)[0]
        rates = {m: [identical_pair(sizes, x) for _, x in records]
                 for m, records in rows.items()}
        low.append(sum(HIST[m]*min(a) for m, a in rates.items()))
        high.append(sum(HIST[m]*max(a) for m, a in rates.items()))
    return min(low), max(high)


def rotations(length):
    """One failure block among the 30 positions, wrapping at the end."""
    for start in range(30):
        yield tuple(int((k-start) % 30 >= length) for k in range(30))


def distribution(b, y, width, weight):
    """Mix uniform block placement with all misses. Check each marginal."""
    mass = [F(0)] * 30
    wins = F(0)
    for bits in rotations(width):
        for i, bit in enumerate(bits):
            mass[i] += bit * weight / 30
        wins += final(b, y, bits) * weight / 30
    check(mass == [RATE]*30, 'Marginal changed')
    check(not final(b, y, (0,)*30), 'All-miss component won')
    return wins


def unrestricted_bounds(pool):
    # With 8 initial hits, either no completion works or a specific future
    # attempt must pass. Test the monotone condition by failing that bit alone.
    checked = set()
    for profile, rows in pool.items():
        sizes = continuation.inventory(profile)[0]
        for _, x in rows[8]:
            if (sizes, x) in checked:
                continue
            b, y = expand(sizes, x)
            check(any(not final(b, y, bits) for bits in rotations(1)),
                  'No necessary bit or impossibility certificate')
            checked.add((sizes, x))
    check(len(checked) == 154, 'Missing eight-hit placements')
    # For m > 8 divide the expected 24 hits by the minimum needed to win.
    cap = {m: RATE if m == 8 else 30*RATE/(37-m) for m in HIST}
    profile = (0, 0, 0, 0, 9, 6)
    history = list(compatible.witness(profile))
    winners = F(0)
    for j, m in STOPPED:
        base = history[j-1].incumbent
        b = tuple(s.count('1') for s in base)
        y = tuple(int(i >= 9 or i in range(0, 2*(m-6), 2)) for i in range(15))
        history[j-1] = compatible.Round(base, tuple(map(str, y)))
        check(distribution(b, y, 6, F(1)) == 0, 'Lower endpoint')
        attained = distribution(b, y, 0 if m == 8 else m-7, cap[m])
        check(attained == cap[m], 'Upper endpoint')
        winners += attained
    compatible.validate(history, profile)
    return F(0), winners


def alternate_policy(keep_completed):
    """Add a strict first-mean improvement requirement on the same 15 tasks."""
    # At least one completed proposal beat column 1. If every later completed
    # row must remain completed under swaps, columns 2 and 3 must be beatable.
    limit = 14 if keep_completed else 15
    upper = max(sum(HIST[m] for m in HIST for col in (b, c) if m > col)
                for b, c in product(range(limit+1), repeat=2)
                if 0 <= 36-b-c <= 14)
    profile = (0, 0, 0, 1, 8, 6)
    template = compatible.witness(profile)
    base = list(template[3].candidate)
    if keep_completed:
        base[8] = '101'
    before = tuple(base[:9] + ['011']*4 + base[13:])
    middle = tuple(base[:9] + ['011']*2 + base[11:])
    after = tuple(base)
    history = []
    reopens, new_stops = [0, 0], [0, 0]
    for j, (_, c) in enumerate(template, 1):
        incumbent = before if j <= 3 else middle if j == 4 else after
        k, m, _, reason = compatible.TABLE[j-1]
        if j in (3, 4):
            c = middle if j == 3 else after
        elif k == 1:
            # Tasks 2 through 8 are all 110.
            c = ('1',) + ('0',)*(15-m) + ('1',)*(m-1)
        else:
            c = tuple(''.join(sorted(row, reverse=True)) for row in c)
        history.append(compatible.Round(incumbent, c))
        for col in range(3):
            losses = sum(old[col] > new[0] for old, new in zip(incumbent, c))
            improved = sum(int(row[0]) for row in c) > sum(int(row[col]) for row in incumbent)
            resume = losses < 3 and improved
            if col == 0:
                check(resume == (reason != 'stop'), 'Alternate policy history')
            elif j > 4:
                reopens[col-1] += (k == 1 and resume)
                new_stops[col-1] += (k == 3 and not resume)
    compatible.validate(history, profile)
    check(sum(reopens) == upper, 'Alternate cap not attained')
    check(not keep_completed or not sum(new_stops), 'Completed decision changed')
    return upper, reopens, new_stops


def denominators(percent, repeats):
    """Integer hit counts giving the specified percentage to two decimals."""
    return [(n, hits) for n in range(12, 16) for hits in range(n*repeats+1)
            if round(F(100*hits, n*repeats), 2) == F(percent)]


if __name__ == '__main__':
    for value in ('71.11', '75.56', '80.00'):
        print('Incumbent %s%% (tasks, hits)' % value, denominators(value, 3))
    print('Candidate 66.67% (tasks, hits)', denominators('66.67', 1))
    pool = continuation.options(HIST)
    for model in (paired_bounds, unrestricted_bounds):
        values = model(pool)
        print(model.__name__, *(f'{a} ({float(a):.9f})' for a in values))
    for preserve in (False, True):
        print('Extra mean test, preserve completed:', preserve, alternate_policy(preserve))
