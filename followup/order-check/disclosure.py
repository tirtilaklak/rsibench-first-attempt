"""Find a smallest fixed set of second-repeat outcomes that determines all decisions."""
import csv
import io
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from identities import verify_cases


def need(ok, message):
    if not ok:
        raise ValueError(message)


def decisions(passed, candidates):
    return tuple(sum(row[i] == '0' for i in passed) >= 3 for row in candidates)


def verify_formula(cases):
    # Each question in the worked example names a specific set of rounds.
    # These are one-based task and round numbers, unlike the 0-based mask.
    groups = (
        ({4}, {5, 7, 8, 11, 12, 13, 14, 15, 16}),
        ({2, 9}, {9, 19}),
        ({2, 9, 3}, {6, 10}),
        ({2, 9, 3, 5}, {17, 20, 24, 28}),
        ({2, 9, 3, 5, 6}, {29}),
    )
    for row, answer in cases.items():
        tasks = {i + 1 for i in row}
        expected = set().union(*(edits for question, edits in groups if tasks & question))
        need(answer == tuple(j in expected for j in range(5, 31)),
             'Task formula gives the wrong round identities')


def validate_input(d):
    for k, digits in (("totals","0123"), ("first","01")):
        s = d[k]
        need(isinstance(s, str) and len(s) == 15 and set(s) <= set(digits), "Invalid "+k)
    need(all(isinstance(x, str) and len(x) == 15 and set(x) <= {"0","1"}
             for x in d["candidates"]), "Nonbinary candidate")
    need(all(0 <= int(t)-int(f) <= 2 for t,f in zip(d["totals"],d["first"],strict=True)),
         "Infeasible remaining repeats")


def render():
    # Read the task-level synthetic example, keeping the identity of each edit.
    d = json.loads((HERE / 'example.json').read_text())
    validate_input(d)
    candidates = d['candidates']
    need(len(candidates) == 26 and all(len(row) == 15 for row in candidates), 'Wrong edits')
    remaining = [int(t) - int(f) for t, f in zip(d['totals'], d['first'])]
    free = [i for i, v in enumerate(remaining) if v == 1]
    need(free == list(range(1, 9)), 'Unexpected free tasks')
    forced = {i for i, v in enumerate(remaining) if v == 2}
    first = {i for i, v in enumerate(d['first']) if v == '1'}

    baseline = decisions(first, candidates)
    cases = {}
    totals = Counter()
    for subset in combinations(free, d['second'] - len(forced)):
        bits = frozenset(subset)
        answer = decisions(forced | bits, candidates)
        cases[bits] = answer
        totals[sum(a and not b for a, b in zip(baseline, answer)),
               sum(b and not a for a, b in zip(baseline, answer))] += 1
    with (HERE / 'alignments.csv').open(encoding='utf8') as f:
        records = list(csv.DictReader(f, strict=True))
        reference = Counter((int(x['reopened']), int(x['new_stops'])) for x in records)
    expected = {}
    for subset, answer in cases.items():
        missed = set(free) - subset
        label = ' '.join(f'T{i+1:02d}' for i in sorted(missed))
        opened = sum(a and not b for a, b in zip(baseline, answer))
        blocked = sum(b and not a for a, b in zip(baseline, answer))
        expected[label] = (opened, blocked, (opened - blocked) * 30)
    actual = {x['second_attempt_missed_tasks']: (int(x['reopened']), int(x['new_stops']),
              int(x['net_attempts'])) for x in records}
    need(len(records) == len(actual) and actual == expected, 'Inconsistent alignment row')
    need(totals == reference and len(cases) == 56, 'Order counts differ')
    need(len(set(cases.values())) == 9, 'Number of distinct schedules differs')

    # Two calculations. Every pair with different schedules must be separated.
    # Equivalently, each group of identical observations must have one schedule.
    conflicts = {x ^ y for x, y in combinations(cases, 2) if cases[x] != cases[y]}
    interchangeable = set()
    for x, y in combinations(free, 2):
        pair = {x, y}
        if all(cases[frozenset(rest) | {x}] == cases[frozenset(rest) | {y}]
               for rest in combinations(set(free) - pair, 2)):
            interchangeable.add((x+1, y+1))
    need(interchangeable == {(2, 9), (7, 8)}, 'Different interchangeable tasks')
    verify_formula(cases)
    verify_cases(cases)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['fixed_tasks_to_check', 'choices', 'sufficient_choices', 'smallest_sets'])
    best = []
    for n in range(len(free) + 1):
        choices = list(combinations(free, n))
        sufficient = []
        for subset in choices:
            keys = set(subset)
            separated = all(keys & gap for gap in conflicts)
            projected = {row & keys for row in cases}
            with_schedule = {(row & keys, value) for row, value in cases.items()}
            need(separated == (len(projected) == len(with_schedule)), 'Conflicting certificates')
            if separated:
                sufficient.append(subset)
        smallest = ''
        if sufficient and not best:
            best = sufficient
            smallest = ' | '.join(' '.join(f'T{i+1:02}' for i in key) for key in best)
        writer.writerow([n, len(choices), len(sufficient), smallest])
    need(best == [(1, 2, 3, 4, 5, 8), (2, 3, 4, 5, 6, 7)], 'Different minimum sets')
    return out.getvalue().encode()


if __name__ == '__main__':
    result = render()
    path = HERE / 'disclosure.csv'
    if sys.argv[1:] == ['--write']:
        path.write_bytes(result)
    need(path.read_bytes() == result, 'Changed disclosure table')
    print('Verified all 256 fixed choices and all 1,456 decisions in 56 orders and nine schedules.')
