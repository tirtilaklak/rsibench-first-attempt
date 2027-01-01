"""Forced, ambiguous and impossible summary records, plus the synthetic example."""
import csv
import json
import sys
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from orders import outcomes, read_record


class TestOrders(unittest.TestCase):
    def test_original_sequence(self):
        # Recheck both synthetic histories directly against the source CSV.
        from check import ROOT, A, B, make
        with (ROOT/'data/rounds.csv').open(encoding='utf8') as src:
            rows = list(csv.DictReader(src))
        with (HERE/'bounds.csv').open(encoding='utf8') as src:
            counts = [(int(x['reopened']), int(x['new_stops'])) for x in csv.DictReader(src)]
        self.assertEqual(set(counts), set(product(range(10), range(18))))
        groups = [[int(d['round']) for d in rows[4:] if (d['reason'] == 'stop') == stop]
                  for stop in (True, False)]
        for r, s in counts:
            picks = set(groups[0][:r] + groups[1][:s])
            for panel in (A, B):
                history = make(panel, picks)
                old = history[0].incumbent
                changed = set()
                for row, (b, c) in zip(rows, history):
                    self.assertEqual(old, b)
                    bs = [sum(map(int, z)) for z in b]
                    cs = [sum(map(int, z)) for z in c]
                    self.assertEqual(sum(bs), int(row['incumbent_passes']))
                    self.assertEqual({len(z) for z in c}, {int(row['repeats'])})
                    self.assertEqual(sum(cs), int(row['candidate_passes']))
                    first = sum(y[0] == '0' and x[0] == '1' for x, y in zip(b, c))
                    second = sum(y[0] == '0' and x[1] == '1' for x, y in zip(b, c))
                    if first > 2:
                        reason = 'stop'
                    elif any(u == 3 and v < 2 for u, v in zip(bs, cs)):
                        reason = 'veto'
                    elif sum(u < v for u, v in zip(bs, cs)) < 2:
                        reason = 'few'
                    elif sum(bs) >= sum(cs):
                        reason = 'mean'
                    else:
                        reason = 'accept'
                        old = c
                    self.assertEqual(row['reason'], reason)
                    if int(row['round']) > 4 and (second > 2) != (reason == 'stop'):
                        changed.add(int(row['round']))
                self.assertEqual(changed, picks if panel == B else set())

    def test_alignment_table(self):
        with (HERE/'alignments.csv').open(encoding='utf8') as src:
            observed = Counter((int(r['reopened']), int(r['new_stops'])) for r in csv.DictReader(src))
        with (HERE/'example.csv').open(encoding='utf8') as src:
            masks = [''.join(t[0] for t in r['synthetic_candidate_by_task'].split())
                     for r in csv.DictReader(src)]
        data = json.loads((HERE/'example.json').read_text(encoding='utf8'))
        self.assertEqual(data['candidates'], masks)
        self.assertEqual(outcomes(**data), observed)
        self.assertEqual((sum(observed.values()), observed[0, 0], observed[9, 9]), (56, 25, 1))

    def test_direct(self):
        # Compare against every binary order on six variable tasks.
        first = '111000' + '0'*9
        totals = '222111' + '0'*9
        masks = ['000111'+'1'*9, '111000'+'1'*9, '000111'+'1'*9]
        for score in range(7):
            expected = Counter()
            for values in product([0, 1], repeat=6):
                if sum(values) == score:
                    expected[2 * (sum(values[:3]) < 3), int(sum(values[3:]) >= 3)] += 1
            self.assertEqual(outcomes(first, totals, score, masks), expected)

    def test_fixed(self):
        self.assertEqual(outcomes('1'*15, '3'*15, 15, ['0'*15]), {(0, 0): 1})
        self.assertEqual(outcomes('1'*15, '1'*15, 0, ['0'*15]), {(1, 0): 1})
        self.assertEqual(outcomes('0'*15, '2'*15, 15, ['0'*15]), {(0, 1): 1})

    def test_observed_tasks(self):
        # Check every compatible observation pattern on the eight free tasks.
        from itertools import combinations
        data = json.loads((HERE/'example.json').read_text(encoding='utf8'))
        with (HERE/'alignments.csv').open(encoding='utf8') as src:
            rows = list(csv.DictReader(src))
        for n in range(9):
            for subset in combinations(range(1, 9), n):
                groups = {}
                for row in rows:
                    missed = {int(t[1:])-1 for t in row['second_attempt_missed_tasks'].split()}
                    mask = ''.join('?' if i not in subset else str(int(i not in missed))
                                   for i in range(15))
                    groups.setdefault(mask, Counter())[int(row['reopened']), int(row['new_stops'])] += 1
                for mask, expected in groups.items():
                    self.assertEqual(outcomes(**data, observed=mask), expected)

    def test_disclosed_histories(self):
        from check import A, B
        data = read_record((HERE/'example.json').read_text(encoding='utf8'))
        for panel, mask, expected in [(A, '?00000??1??????', (0, 0)),
                                      (B, '?00100??0??????', (9, 9))]:
            full = ''.join(row[1] for row in panel)
            for observed in (full, mask):
                self.assertEqual(outcomes(**data, observed=observed), {expected: 1})

    def test_conflicting_observations(self):
        data = json.loads((HERE/'example.json').read_text(encoding='utf8'))
        for mask in ['?', 'X'*15, '0'+'?'*14, '?'+'1'*4+'?'*10, '?'+'0'*6+'?'*8]:
            with self.assertRaises(ValueError):
                outcomes(**data, observed=mask)
        self.assertEqual(outcomes(**data, observed='?'*15), outcomes(**data))

    def test_input_fields(self):
        text = (HERE/'example.json').read_text(encoding='utf8')
        self.assertEqual(read_record(text), json.loads(text))
        for extra in ['"second":5', '"observed":null', '"identifier":1']:
            with self.assertRaises(ValueError):
                read_record('{' + extra + ',' + text.split('{', 1)[1])

    def test_invalid(self):
        valid = ['0'*15, '1'*15, 8, ['1'*15]]
        for key, wrong in [(0, '01'), (1, '3'*15), (2, True), (2, 16), (3, []), (3, ['?'*15])]:
            args = valid.copy()
            args[key] = wrong
            with self.assertRaises(ValueError):
                outcomes(*args)


if __name__ == '__main__':
    unittest.main()
