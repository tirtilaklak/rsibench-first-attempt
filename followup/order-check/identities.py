"""Recheck round identities from the CSV and build pairs with identical change counts."""
import csv
import io
import sys
from collections import Counter, defaultdict
from itertools import product
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROUNDS = tuple(range(5, 31))


def require(ok, why):
    if not ok:
        raise ValueError(why)


def load(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def encode(rows):
    out = io.StringIO()
    csv.writer(out, lineterminator='\n').writerows(rows)
    return out.getvalue().encode('utf8')


def numbers(items):
    return ' '.join(map(str, sorted(items)))


def historical_rows():
    rows = load(ROOT / 'data/rounds.csv')
    require([int(r['round']) for r in rows] == list(range(1, 31)), 'Source round order')
    return {int(r['round']): r for r in rows[4:]}


def original(rows):
    by_attempts = {i for i, r in rows.items() if r['repeats'] == '1'}
    by_reason = {i for i, r in rows.items() if r['reason'] == 'stop'}
    require(by_attempts == by_reason and len(by_reason) == 9, 'Original stop labels')
    return by_reason


def fixed_example():
    """Independent of the JSON, the five questions and the subset generator.

    Use the synthetic CSV's round labels and first bits directly. Read the
    incumbent totals from the published example: T01 and T10..15 are forced
    passes on repeat two. Scan all byte patterns for T02..T09.
    """
    source = historical_rows()
    baseline = original(source)
    rows = load(HERE / 'example.csv')
    require([int(r['round']) for r in rows] == list(ROUNDS), 'Synthetic round order')
    misses = {}
    for r in rows:
        j = int(r['round'])
        ref = source[j]
        words = r['synthetic_candidate_by_task'].split()
        require(len(words) == 15 and all(set(w) <= {'0', '1'} and
                len(w) == int(ref['repeats']) for w in words), 'Malformed synthetic row')
        require(sum(w.count('1') for w in words) == int(ref['candidate_passes']) and
                ref['reason'] == r['original_reason'], 'Synthetic row differs from source')
        misses[j] = int(''.join('1' if w[0] == '0' else '0' for w in words), 2)
    first = int('0' + '1' * 14, 2)
    require({j for j in ROUNDS if (first & misses[j]).bit_count() >= 3} == baseline,
            'Historical and synthetic first stops differ')
    groups = defaultdict(Counter)
    cases = {}
    table = [['second_passes_among_tasks_2_to_9', 'stopped_rounds', 'reopened_rounds',
              'newly_stopped_rounds', 'scheduled_attempts']]
    for byte in range(256):
        if byte.bit_count() != 3:
            continue
        second = (1 << 14) | (byte << 6) | 63
        tasks = frozenset(i for i in range(2, 10) if second & (1 << (15 - i)))
        stopped = frozenset(j for j, lost in misses.items() if (second & lost).bit_count() >= 3)
        cases[tasks] = stopped
        groups[len(stopped)][stopped] += 1
        attempts = 15 * len(stopped) + 45 * (26 - len(stopped))
        table.append([numbers(tasks), numbers(stopped), numbers(baseline - stopped),
                      numbers(stopped - baseline), attempts])
    require(len(cases) == 56 and len(groups) == 8, 'Fixed order or count totals')
    ambiguous = {k for k, records in groups.items() if len(records) > 1}
    require(ambiguous == {9}, 'Different ambiguous total')
    other = frozenset({5, 7, 8, 11, 12, 13, 14, 15, 16})
    require(groups[9] == Counter({frozenset(baseline): 25, other: 1}), 'Nine-stop identities')
    require(all((4 in key) == (stops == other) for key, stops in cases.items()
                if len(stops) == 9), 'Task 4 does not resolve a nine-stop schedule')
    return cases, encode(table)


def verify_cases(cases):
    """Compare the JSON-based result with the independently labeled CSV result."""
    expected, _ = fixed_example()
    allowed = {frozenset(i - 1 for i in key) for key in expected}
    require(all(type(k) is frozenset and all(type(i) is int for i in k) for k in cases)
            and set(cases) == allowed, 'Wrong alignment keys')
    for key, flags in cases.items():
        require(len(flags) == 26 and all(type(v) is bool for v in flags), 'Invalid stop flags')
        actual = frozenset(j for j, take in zip(ROUNDS, flags) if take)
        tasks = frozenset(i + 1 for i in key)
        require(actual == expected.get(tasks), 'CSV identity mismatch on tasks ' + numbers(tasks))


def candidate(j, a, b):
    """One challenger shared by two synthetic histories with requested stop flags."""
    from check import SEED, TABLE, flipped
    _, score, _, reason = TABLE[j - 1]
    originally_stopped = reason == 'stop'

    def exchange(row, task):
        cells = list(row)
        cells[3], cells[task - 1] = cells[task - 1], cells[3]
        return tuple(cells)

    if a != b:
        # The existing construction changes the original decision only in B.
        # Trading 4 and 9 on the challenger reverses the roles of A and B.
        row = flipped(score, reason)
        return row if a == originally_stopped else exchange(row, 9)
    if a == originally_stopped:
        return SEED[j - 1].candidate
    if a:
        # The original completion now misses T08 instead of T04. Both panels pass T08.
        return exchange(flipped(score, reason), 8)
    # A stopped challenger can miss 4..7 tasks, with at most two paired
    # losses on each second column. Tasks 2, 3, 5 and 6 fail in both.
    missed = (2, 3, 5, 6, 4, 9, 10)[:15 - score]
    return tuple('0' if i in missed else '1' for i in range(1, 16))


def verify_pair(stops_a, stops_b):
    """Validate all 30 rows and screen each target from the shared first outcomes."""
    from check import A, B, PROFILE, SEED
    from compatible import Round, validate
    rows = historical_rows()
    baseline = original(rows)
    common = {j: candidate(j, j in stops_a, j in stops_b) for j in ROUNDS}
    for panel, target in [(A, stops_a), (B, stops_b)]:
        history = list(SEED[:3]) + [Round(SEED[3].incumbent, panel)]
        history += [Round(panel, common[j]) for j in ROUNDS]
        validate(history, PROFILE)
        for j, row in enumerate(history[4:], 5):
            ref = rows[j]
            require(row.candidate == common[j] and int(ref['candidate_passes']) ==
                    sum(word.count('1') for word in common[j]), 'Candidate score mismatch')
            require(len({len(w) for w in common[j]}) == 1 and
                    len(common[j][0]) == int(ref['repeats']), 'Wrong attempt count')
        for col, wanted in [(0, baseline), (1, target)]:
            actual = {j for j in ROUNDS if
                      sum(x[col] > y[0] for x, y in zip(panel, common[j])) >= 3}
            require(actual == wanted, 'Wrong target round identities')
    return common


def pair_tables():
    """Verify four decisions for each row, then realize each equal-budget maximum."""
    from check import A, B, TABLE
    rows = historical_rows()
    for j in ROUNDS:
        require(tuple(map(str, TABLE[j - 1])) == tuple(rows[j][k] for k in
                ('repeats', 'candidate_passes', 'incumbent_passes', 'reason')), 'Source row mismatch')
    require(A == ('011',) + ('101',) * 5 + ('110',) * 3 + ('111',) * 6 and
            B == tuple(A[{3: 8, 8: 3}.get(i, i)] for i in range(15)), 'Unexpected panels')
    for a, b in product((False, True), repeat=2):
        verify_pair(set(ROUNDS) if a else set(), set(ROUNDS) if b else set())
    initial = original(rows)
    completed = set(ROUNDS) - initial
    limits = [['reopened_each', 'new_stops_each', 'possible_schedules_across_constructions',
               'max_differing_decisions', 'stopped_rounds_A', 'stopped_rounds_B']]
    example = [['round', 'synthetic_candidate_by_task', 'losses_first',
                'losses_second_A', 'losses_second_B', 'stop_A', 'stop_B']]
    for k in range(10):
        def extremes(pool):
            seq = sorted(pool)
            return set(seq[:k]), set(seq[::-1][:k])
        ra, rb = extremes(initial)
        sa, sb = extremes(completed)
        left, right = (initial - ra) | sa, (initial - rb) | sb
        require(len(left) == len(right) == 9 and len(initial - left) == len(initial - right)
                == k == len(left - initial) == len(right - initial), 'Wrong change counts')
        bound = 2 * min(k, 9 - k) + 2 * min(k, 17 - k)
        require(len(left ^ right) == bound, 'Unattained maximum')
        common = verify_pair(left, right)
        if k == 5:
            for j in ROUNDS:
                def count(panel, pos):
                    return sum(u[pos] == '1' and v[0] == '0' for u, v in zip(panel, common[j]))
                example.append([j, ' '.join(common[j]), count(A, 0), count(A, 1),
                                count(B, 1), int(j in left), int(j in right)])
        limits.append([k, k, comb(9, k) * comb(17, k), bound, numbers(left), numbers(right)])
    require(sum(row[2] for row in limits[1:]) == comb(26, 9) == 3_124_550, 'Schedule total')
    return {'equal-counts.csv': encode(limits), 'five-each.csv': encode(example)}


def verify_files():
    tables = {'stops.csv': fixed_example()[1], **pair_tables()}
    for name, data in tables.items():
        require((HERE / name).read_bytes() == data, 'Changed table ' + name)


sys.path.insert(0, str(HERE))
if __name__ == '__main__':
    verify_files()
    print('Verified 56 round lists, four stop patterns per edit and ten equal-budget maxima.')
