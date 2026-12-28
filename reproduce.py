"""Regenerate or check all research tables offline. Run at repository root."""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import os, sys, tempfile

import compatible, continuation as continuation, independent, rule
from source import check

DATA = Path(__file__).resolve().parent/'data'
RATES = (70,80,85,90,95)
HIST = Counter(m for k,m,b,r in compatible.TABLE if k == 1)
STOPPED = [(i,m) for i,(k,m,b,r) in enumerate(compatible.TABLE,1) if k==1]


def write(folder,name,header,rows):
    with (folder/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def swaps():
    """110 puts the single spare miss in column three. Mirror for column two."""
    q=(0,0,4,0,1,10)
    failures={8:(4,1,2),9:(4,0,2),10:(4,0,1),11:(4,0,0)}
    for label in ('stable','sensitive'):
        hits={}
        for j,m in STOPPED:
            a,b,c=failures[m] if label=='sensitive' else (0,0,15-m)
            hits[j]=(0,0,4-a,0,1-b,10-c)
        hist=compatible.witness(q,hits)
        count=0
        for j,(base,prop) in enumerate(hist[4:],5):
            loss=[sum(x[t]>y[0] for x,y in zip(base,prop)) for t in range(3)]
            if len(prop[0])==3:
                check(max(loss)<3,'Full evaluation changed')
                continue
            check(loss[0]>=3,'Original decision lost')
            count+=sum(z<3 for z in loss[1:])
            yield [label,j,sum(int(x) for x in prop),*loss,*[int(z<3) for z in loss[1:]]]
        check(count==(0 if label=='stable' else 17),'Swap endpoints')


def sensitivity(pool):
    _,_,low,high=independent.frontiers()
    for pct in range(101):
        p=F(pct,100)
        a,b=[s[1] for s in continuation.extrema(HIST,pool,p)]
        check(a==min(independent.expectation(c,p) for c in low)
              and b==max(independent.expectation(c,p) for c in high),'Expectation disagreement')
        yield [pct,format(float(a),'.12f'),format(float(b),'.12f'),
               format(float(continuation.mean_only(HIST,p)),'.12f')]


def verify_layouts(pool):
    check(len(pool)==109 and HIST==independent.MULTIPLICITY,'Profile count or row error')
    for q,rows in pool.items():
        other=set()
        for m,h,c in independent.layouts(q):
            x=(h[0],h[1]+h[2],h[3]+h[4],h[5])
            other.add((m,x,c+(0,)*(5-len(c))))
        first={(m,x,c) for m,values in rows.items() for c,x in values}
        check(other==first,'Continuation coefficients differ')
        for m,x,c in sorted(first):
            yield (*q,m,*x,*c)


def gate():
    for q in rule.profiles():
        compatible.witness(q)
        for rate in RATES:
            p=rule.probabilities(q,F(rate,100))
            yield (*q,rate,*(format(float(p[k]),'.12g') for k in
                              ('accept','unscreened','stop','lost','only_mean','reject26')))


TABLES = ("coefficients.csv", "prospective.csv", "rounds.csv", "sensitivity.csv", "swaps.csv")
FILES = TABLES + ("SHA256SUMS",)


def inventory(folder, allow_empty=False):
    """Refuse a mixed directory, links or an incomplete previous release."""
    check(folder.is_dir() and not folder.is_symlink(), 'Expected a data directory')
    names = {p.name for p in folder.iterdir()}
    if not names and allow_empty:
        return
    check(names == set(FILES), 'Inventory changed')
    for name in FILES:
        path = folder/name
        check(path.is_file() and not path.is_symlink(), 'Expected a regular file: '+name)


def _render(dest):
    name='n00 n10 n11 n20 n21 n31 '
    pool=continuation.options(HIST)
    write(dest,'rounds','round repeats candidate_passes incumbent_passes reason',
          ((j,*r) for j,r in enumerate(compatible.TABLE,1)))
    write(dest,'swaps','example round hits losses_1 losses_2 losses_3 resume_2 resume_3',swaps())
    write(dest,'coefficients',name+'hits x0 x1 x2 x3 c0 c1 c2 c3 c4',verify_layouts(pool))
    write(dest,'sensitivity','p_percent lower upper mean_only',sensitivity(pool))
    write(dest,'prospective',name+'p_percent accept no_screen stop forgone mean_only reject26',gate())
    manifest = ''.join(sha256((dest/name).read_bytes()).hexdigest()+'  '+name+'\n'
                       for name in TABLES)
    (dest/'SHA256SUMS').write_bytes(manifest.encode('ascii'))
    inventory(dest)


def build(dest):
    inventory(dest, allow_empty=True)
    # Finish all computations and validation before touching published bytes.
    with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
        tmp = Path(stage)
        _render(tmp)
        inventory(dest, allow_empty=True)
        for name in FILES:
            os.replace(tmp/name, dest/name)


def verify(folder=DATA):
    inventory(folder)
    with tempfile.TemporaryDirectory() as stage:
        tmp = Path(stage)
        _render(tmp)
        for name in FILES:
            check((folder/name).read_bytes() == (tmp/name).read_bytes(), 'Mismatch: '+name)
    print('Reproduced 30 rounds, 109 profiles, 4,979 layouts and 101 sensitivity points.')


if __name__=='__main__':
    if sys.argv[1:]==['--write']:
        build(DATA)
    elif sys.argv[1:]:
        raise SystemExit('Usage: python3 reproduce.py [--write]')
    else:
        verify()
