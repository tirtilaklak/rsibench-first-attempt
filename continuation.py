"""Finite identification of the number of fixed proposals clearing a full test.

Every possible missing bit is a candidate pass/fail, never an imputed observation.
Only Python integer arithmetic is used to compare proposed extrema.
"""
from collections import defaultdict, Counter
from functools import lru_cache
from itertools import product
from math import comb
from fractions import Fraction
from rule import profiles

# For each of the four incumbent scores the first bit is irrelevant to the
# final checks. It matters only to whether the observed screen is possible.
def inventory(profile):
    a,b,c,d,e,f = profile
    return (a,b+c,d+e,f), (0,c,e,f)


def placements(profile, m):
    """Enumerate histograms of candidate first hits by incumbent score.

    Max simultaneous first-hit losses = sum min(incumbent first hits, candidate
    misses) within each group. Each maximum can be attained by matching misses
    first against incumbent first hits. Only a lower limit on losses is known.
    """
    sizes, hits = inventory(profile)
    for x in product(*(range(v+1) for v in sizes)):
        if sum(x) == m and sum(min(h,n-y) for h,n,y in zip(hits,sizes,x)) >= 3:
            yield x


@lru_cache(None)
def coefficients(sizes, x):
    """Counts of accepted suffixes by number of *failures* among 30 bits."""
    m = sum(x)
    if not (8 <= m <= 11 and sum(sizes) == 15 and sum(j*n for j,n in enumerate(sizes)) == 36
            and len(x) == len(sizes) == 4 and all(0 <= a <= b for a,b in zip(x,sizes))):
        raise ValueError('invalid placement')
    limit = m - 7
    states = {(0,0): 1}
    for b,(n,y) in enumerate(zip(sizes,x)):
        for first in (1,)*y + (0,)*(n-y):
            nxt = defaultdict(int)
            for (fails,gains),ways in states.items():
                for d in range(3):
                    current = first + 2 - d
                    if fails+d <= limit and not (b == 3 and current < 2):
                        nxt[fails+d,min(2,gains+(current > b))] += ways*comb(2,d)
            states = nxt
    return tuple(states.get((d,2),0) for d in range(5))


def poly(c,p):
    """Common denominator p.denominator**30. All results exact."""
    a,b = p.numerator,p.denominator
    return sum(v*a**(30-d)*(b-a)**d for d,v in enumerate(c))


def options(hist):
    return {h:{m:[(coefficients(inventory(h)[0],x),x) for x in placements(h,m)]
               for m in hist} for h in profiles()}


def extrema(hist, pool, p):
    """The placement can vary by proposal, the incumbent cannot."""
    values = {c:poly(c,p) for rows in pool.values() for v in rows.values() for c,x in v}
    result = []
    for name,choose in [('low',min),('high',max)]:
        candidates=[]
        for h,rows in pool.items():
            best = [choose((values[c],x,c) for c,x in rows[m]) for m in sorted(hist)]
            total = sum(hist[m]*r[0] for m,r in zip(sorted(hist),best))
            candidates.append((total,h,best))
        v,h,best = choose(candidates)
        result.append((name, Fraction(v,p.denominator**30),h,best))
    return result


def mean_only(hist,p):
    return sum(n*sum(comb(30,k)*p**(30-k)*(1-p)**k for k in range(m-6)) for m,n in hist.items())
