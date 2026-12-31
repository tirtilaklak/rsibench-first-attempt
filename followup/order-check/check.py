"""Sharp scheduling bounds for one saved-column switch. Standard library only."""
import csv
import hashlib
import io
import sys
from pathlib import Path
from itertools import combinations

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from compatible import Round, TABLE, validate, witness

PLAN = '289e7e47fcc5705f630e4f6b3a9694c6ce8d1befcf577697a1d9d86969c527d0'
PROFILE = (0, 0, 0, 1, 8, 6)
SEED = witness(PROFILE)
# Rows are tasks. Each three-bit string lists passes in saved order.
A = ('011',) + ('101',) * 5 + ('110',) * 3 + ('111',) * 6
B = tuple(A[{3: 8, 8: 3}.get(i, i)] for i in range(15))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def totals(panel):
    return tuple(col.count('1') for col in zip(*panel))


def flipped(score, reason):
    """Challenger that gives the specified original reason and changes screen in B."""
    if reason == 'stop':
        missed = {9, 10, *(8, 1, 2, 4, 5)[:13-score]}
        return tuple('0' if i in missed else '1' for i in range(15))
    c = list(A)
    c[3] = '011'
    c[9] = '010' if reason == 'veto' else '011'
    start = 34 if reason == 'veto' else 35
    gains = 2 if reason == 'mean' else max(0, score-start)
    for i in range(1, 1 + gains):
        c[i] = '111'
    for i in range(10, 10 + start + gains - score):
        c[i] = '110'
    return tuple(c)


def make(incumbent, selected):
    history = list(SEED[:3]) + [Round(SEED[3].incumbent, incumbent)]
    for j, (_, score, _, reason) in enumerate(TABLE[4:], start=5):
        c = flipped(score, reason) if j in selected else SEED[j-1].candidate
        history.append(Round(incumbent, c))
    validate(history, PROFILE)
    return tuple(history)


def losses(panel, challenger):
    misses = {i for i, bits in enumerate(challenger) if bits[0] == '0'}
    return tuple(sum(int(panel[i][k]) for i in misses) for k in range(3))


def screens(h):
    changes = [set(), set()]
    for j, ((b, c), (repeats, _, _, reason)) in enumerate(zip(h, TABLE), start=1):
        x, y, _ = losses(b, c)
        check((x >= 3) == (reason == 'stop') == (repeats == 1), 'Original screen')
        if j > 4 and (x >= 3) != (y >= 3):
            changes[int(x < 3)].add(j)
    return changes


def audit():
    check(hashlib.sha256((HERE/'plan.md').read_bytes()).hexdigest() == PLAN, 'Plan')
    with (ROOT/'data/rounds.csv').open(encoding='utf8') as src:
        rows = list(csv.DictReader(src))
    check(len(rows) == 30, 'Missing rounds')
    for j, (row, entry) in enumerate(zip(rows, TABLE), 1):
        check(list(row.values()) == list(map(str, (j, *entry))), 'Mismatched source row')
    check(totals(A) == totals(B) == (14, 10, 12), 'Repeat totals')
    check(all(x[0] == y[0] and sorted(x) == sorted(y) for x, y in zip(A, B)), 'Task totals')
    check([i for i, v in enumerate(A) if v != B[i]] == [3, 8], 'Two changed tasks')
    stops = [j for j in range(5, 31) if TABLE[j-1][0] == 1]
    done = [j for j in range(5, 31) if j not in stops]
    check((len(stops), len(done)) == (9, 17), 'Wrong partition')
    grid = [['reopened', 'new_stops', 'continuations', 'changed_decisions', 'net_attempts']]
    for r in range(10):
        for s in range(18):
            opened, closed = set(stops[:r]), set(done[:s])
            h, k = [make(v, opened | closed) for v in (A, B)]
            check(h[:3] == k[:3] and h[3].incumbent == k[3].incumbent, 'Early history')
            check([row.candidate for row in h[4:]] == [row.candidate for row in k[4:]],
                  'Post-round-four records')
            check(screens(h) == [set(), set()], 'Stable control')
            check(screens(k) == [opened, closed], 'Unexpected switch')
            grid.append([r, s, 17+r-s, r+s, 30*(r-s)])
    check(max(g[3] for g in grid[1:] if g[4] == 0) == 18, 'Equal budget')
    check({g[4] for g in grid[1:]} == set(range(-510, 271, 30)), 'Net changes')
    # Equal-budget example. Hold its candidate records fixed throughout the next check.
    base = make(A, set(stops + done[:9]))
    example = [['round', 'original_reason', 'synthetic_candidate_by_task',
                'losses_first', 'losses_second_A', 'losses_second_B']]
    for j, (_, c) in enumerate(base[4:], 5):
        example.append([j, TABLE[j-1][-1], ' '.join(c),
                        losses(A, c)[0], losses(A, c)[1], losses(B, c)[1]])
    # Exploratory: enumerate every alignment for this one fixed set of candidate records.
    alignment = [['second_attempt_missed_tasks', 'reopened', 'new_stops', 'net_attempts']]
    for missed in combinations(range(1, 9), 5):
        b = ('011',) + tuple('101' if i in missed else '110' for i in range(1, 9)) + ('111',)*6
        history = make(b, set(stops + done[:9]))
        r, s = map(len, screens(history))
        alignment.append([' '.join('T%02d' % (v+1) for v in missed), r, s, 30*(r-s)])
    check(len(alignment) == 57, 'Alignment count')
    return {'bounds.csv': grid, 'example.csv': example, 'alignments.csv': alignment}


def encode(rows):
    stream = io.StringIO()
    csv.writer(stream, lineterminator='\n').writerows(rows)
    return stream.getvalue().encode('utf8')


if __name__ == '__main__':
    for name, table in audit().items():
        check((HERE/name).read_bytes() == encode(table), 'Mismatch in '+name)
    print('Verified 180 paired constructions and all 56 alignments for the example.')
