import csv
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from followup import audit, sweep
from robustness import paired_bounds
from reproduce import HIST
from continuation import options

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text())


class Followup(unittest.TestCase):
    def setUp(self):
        self.record = load('../examples/decision-v1.json')
        self.loss = load('loss.json')

    def test_unknown_and_reopened(self):
        a = audit.audit(self.record)
        self.assertIsNone(a['final'])
        self.assertEqual(a['reopen'], ['b2', 'b3'])
        self.assertEqual(a['required_extra_passes'], 26)

    def test_same_total_opposite_verdict(self):
        loss, win = [audit.audit(self.record, load(f'{name}.json'))['final']
                     for name in ('loss', 'win')]
        self.assertEqual((loss['passes'], win['passes']), (37, 37))
        self.assertEqual((loss['reason'], win['reason']), ('veto', 'accept'))
        self.assertEqual(loss['veto_tasks'], ['06'])

    def test_mask_order_and_reuse(self):
        for key, bad in [('valid_masks', ['0'*15, '1'*15]), ('denominator', 29),
                         ('repeat_order', ['a1', 'a3']), ('first_outcomes', '1'*15),
                         ('task_order', self.record['task_order'][::-1])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit.audit(self.record, dict(self.loss, **{key: bad}))

    def test_screen_and_score(self):
        self.record['screen']['losses_by_repeat'] = [3, 0, 0]
        with self.assertRaises(ValueError):
            audit.audit(self.record)
        self.record['screen']['losses_by_repeat'] = [4, 0, 0]
        self.record['candidate']['passes'] = 10
        with self.assertRaises(ValueError):
            audit.audit(self.record)

    def test_sweep(self):
        output = io.StringIO()
        with redirect_stdout(output):
            sweep.main()
        self.assertEqual(output.getvalue().encode(), (HERE/'sweep.csv').read_bytes())
        points = list(sweep.rows())
        with (HERE.parent/'data'/'sensitivity.csv').open() as f:
            original = list(csv.DictReader(f))
        self.assertEqual(len(points), 101)
        self.assertEqual(len(original), 101)
        for (p, a, b, c, d), row in zip(points, original):
            self.assertEqual((p, f'{float(a):.12f}', f'{float(b):.12f}'),
                             (int(row['p_percent']), row['lower'], row['upper']))
            self.assertTrue(0 <= c <= d <= 9)
        self.assertEqual(points[80][3:], paired_bounds(options(HIST)))
        self.assertEqual([next(r[0] for r in points if r[i] >= 1)
                          for i in range(1, 5)], [88, 81, 87, 80])
