"""Cross-check regret by enumerating challenger selections and minimum overlap."""
import csv
from collections import defaultdict
from itertools import combinations
from math import isclose
from pathlib import Path
import sys
import allocation as a

sys.path.insert(0,str(a.HERE.parent.parent))
from independent import layouts
from rule import profiles


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(path):
    with Path(path).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def verify_sources(data):
    # independent.py enumerates actual missed positions instead of using
    # the release's recurrence for computing the coefficients.
    require(set(profiles())==set(data) and len(data)==109, 'incumbents')
    for profile in data:
        observed = {(m,x,c) for m, group in data[profile].items() for c,x in group}
        rebuilt = set()
        for m,(i,j,k,l,u,v),counts in layouts(profile):
            rebuilt.add((m,(i,j+k,l+u,v),counts+(0,)*(5-len(counts))))
        require(observed==rebuilt, 'incompatible placement')


def check_allocations(stops, data):
    buckets = defaultdict(list)
    for row in table(a.HERE/'allocations.csv'):
        buckets[int(row['pct']),int(row['attempts'])//30].append(row)
    ordered = sorted(stops, key=lambda i:(-stops[i],i))
    sweep = {int(row['p_percent']):row for row in table(a.HERE.parent/'sweep.csv')}
    scores = {8,9,10,11}
    require(len(buckets)==72 and len(stops)==9,'design')
    for p in a.RATES:
        pool = []
        for profile, group in data.items():
            cells = {}
            for m in scores:
                rates = [sum(v*p**(30-i)*(100-p)**i for i,v in enumerate(c)) for c,x in group[m]]
                cells[m] = min(rates),max(rates)
            pool.append(cells)
        for k in range(1,10):
            # Compare actual sets of round IDs. Against an alternative set,
            # only rounds entering or leaving contribute to the difference.
            chosen = set(ordered[:k])
            alternatives = set()
            for other in combinations(ordered,k):
                add = tuple(sorted(stops[i] for i in set(other)-chosen))
                drop = tuple(sorted(stops[i] for i in chosen-set(other)))
                alternatives.add((add,drop))
            gap = max(sum(c[m][1] for m in add)-sum(c[m][0] for m in drop)
                      for add,drop in alternatives for c in pool)
            row = buckets[p,k][0]
            expected = ' '.join(str(sum(stops[i]==m for i in chosen)) for m in sorted(scores))
            require(row['take_8_9_10_11']==expected, 'order')
            require(row['worst_regret']==a.fmt(gap), 'oracle challenge')
            require(row['min_regret']==row['max_low']=='1', 'fixed policy frontier')
            for j,field,op in [(0,'low',min),(1,'high',max)]:
                total = op(sum(c[stops[i]][j] for i in chosen) for c in pool)
                require(a.fmt(total)==row[field], 'endpoint')
                require(isclose(float(row['random_'+field]),k*float(sweep[p]['independent_'+field])/9,
                                rel_tol=1e-10), 'uniform sample expectation')
    require(buckets[75,4][0]['worst_regret']=='0','zero regret example')
    require(0.0001547 < float(buckets[80,4][0]['worst_regret']) < 0.0001548,
            'highest score need not win')
    require(0.723 < float(buckets[95,4][0]['worst_regret']) < 0.724,'rate sensitivity')
    return buckets


def verify_witnesses(stops,data,buckets):
    records = defaultdict(list)
    for row in table(a.HERE/'witnesses.csv'):
        records[int(row['pct']),int(row['attempts'])//30].append(row)
    require(set(records)==set(buckets),'missing witness')
    for (p,k),rows in records.items():
        require(len({r['profile'] for r in rows})==1 and len(rows)==9, 'shared incumbent')
        require({int(r['round']) for r in rows}==set(stops),'missing round')
        for row in rows:
            profile = tuple(map(int,row['profile'].split()))
            m = stops[int(row['round'])]
            x = tuple(map(int,row['placement'].split()))
            c = {x_:c_ for c_,x_ in data[profile][m]}[x]
            score = sum(v*p**(30-i)*(100-p)**i for i,v in enumerate(c))
            require(int(row['hits'])==m and a.fmt(score)==row['win_probability'], 'witness score')
        for field in ('selected','oracle'):
            require(sum(int(r[field]) for r in rows)==k,'budget')
        gain = sum((int(r['oracle'])-int(r['selected']))*float(r['win_probability']) for r in rows)
        require(abs(gain-float(buckets[p,k][0]['worst_regret']))<1e-10,'witness shortfall')


if __name__ == '__main__':
    for filename, content in a.output().items():
        require((a.HERE/filename).read_bytes()==content.encode(),filename)
    stops,data = a.load()
    verify_sources(data)
    verify_witnesses(stops,data,check_allocations(stops,data))
    print('109 profiles, 712 allocations and 72 worst-case histories verified.')
