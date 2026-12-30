"""Compare fixed audit samples under conditional, independent future attempts."""
import csv
from collections import defaultdict
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent.parent / 'data'
COUNTS = (8, 9, 10, 11)
RATES = (50, 70, 75, 80, 85, 90, 95, 100)
PINS = {
    'rounds': '5d92948ed5ea83f08542c471060644db2b347f4e68d6650d39ce2d78ab8d391d',
    'coefficients': '97cbda3d8b1bebf9bd30f0783b93d588282f4604badbb8a2e7fc3b132e12457c',
}


def source(name):
    raw = (DATA / (name + '.csv')).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('Unexpected source file ' + name)
    return csv.DictReader(StringIO(raw.decode()))


def load():
    stops = {int(r['round']): int(r['candidate_passes'])
             for r in source('rounds') if r['reason'] == 'stop'}
    data = defaultdict(lambda: defaultdict(list))
    for row in source('coefficients'):
        profile = tuple(int(row[n]) for n in ('n00', 'n10', 'n11', 'n20', 'n21', 'n31'))
        data[profile][int(row['hits'])].append(
            (tuple(int(row['c'+str(i)]) for i in range(5)),
             tuple(int(row['x'+str(i)]) for i in range(4))))
    return stops, data


def envelopes(data, pct):
    """Numerators over 100**30. Retain placements for endpoint witnesses."""
    weights = [pct ** (30-d) * (100-pct) ** d for d in range(5)]
    for profile, group in data.items():
        cells = []
        for hits in COUNTS:
            values = [(sum(c*w for c, w in zip(coeff, weights)), x)
                      for coeff, x in group[hits]]
            cells.append((min(values), max(values)))
        yield profile, cells


def evaluate(pool, sizes, take):
    # Enlarging a selected probability can never increase the oracle's
    # advantage. Enlarging an unselected probability can never decrease it.
    k = sum(take)
    lower, upper, regret = [], [], []
    for profile, cells in pool:
        chosen = sum(n * lo[0] for n, (lo, hi) in zip(take, cells))
        lower.append(chosen)
        upper.append(sum(n * hi[0] for n, (lo, hi) in zip(take, cells)))
        scores = [v for size, n, (lo, hi) in zip(sizes, take, cells)
                  for v in [lo[0]]*n + [hi[0]]*(size-n)]
        regret.append((sum(sorted(scores, reverse=True)[:k])-chosen, profile))
    return min(lower), max(upper), max(regret)


def fmt(numerator, divisor=1):
    return format(numerator / (divisor * 100**30), '.12g')


def vector(xs):
    return ' '.join(map(str, xs))


def output():
    stops, data = load()
    sizes = tuple(list(stops.values()).count(h) for h in COUNTS)
    rows = StringIO()
    writer = csv.writer(rows, lineterminator='\n')
    writer.writerow('pct attempts take_8_9_10_11 low high worst_regret max_low min_regret '
                    'random_low random_high'.split())
    witnesses = StringIO()
    cert = csv.writer(witnesses, lineterminator='\n')
    cert.writerow('pct attempts profile round hits selected placement win_probability oracle'.split())
    for pct in RATES:
        pool = list(envelopes(data, pct))
        values = {n: evaluate(pool, sizes, n) for n in product(*(range(v+1) for v in sizes))}
        for k in range(1, len(stops)+1):
            options = sorted(n for n in values if sum(n) == k)
            best_low = max(values[n][0] for n in options)
            least_regret = min(values[n][2][0] for n in options)
            for n in options:
                low, high, (regret, profile) = values[n]
                writer.writerow([pct, 30*k, vector(n), *map(fmt, (low, high, regret)),
                                 int(low == best_low), int(regret == least_regret),
                                 *(fmt(k*v, len(stops)) for v in values[sizes][:2])])
            # A concrete history attaining the largest gap for highest scores first.
            profile = values[options[0]][2][1]
            cells = dict(pool)[profile]
            selected = sorted(stops, key=lambda r: (-stops[r], r))[:k]
            scores = {r: cells[COUNTS.index(h)][int(r not in selected)] for r,h in stops.items()}
            oracle = sorted(stops, key=lambda r: (-scores[r][0], r))[:k]
            for r, (score, placement) in scores.items():
                cert.writerow([pct, 30*k, vector(profile), r, stops[r], int(r in selected),
                               vector(placement), fmt(score), int(r in oracle)])
    return {'allocations.csv': rows.getvalue(), 'witnesses.csv': witnesses.getvalue()}


if __name__ == '__main__':
    for file, content in output().items():
        (HERE / file).write_bytes(content.encode())
