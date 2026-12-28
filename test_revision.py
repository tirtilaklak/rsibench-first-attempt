"""Regression tests for the working paper 1.1 and data packaging."""
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import continuation
import decision
import reproduce as rep
import robustness as rob
from manuscript import plot


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = continuation.options(rep.HIST)

    def test_separate_denominators(self):
        for pct, n in (('71.11', 32), ('75.56', 34), ('80.00', 36)):
            self.assertEqual(rob.denominators(pct, 3), [(15, n)])
        self.assertEqual(rob.denominators('66.67', 1), [(12, 8), (15, 10)])

    def test_hypothetical_first_mean(self):
        self.assertEqual(rob.alternate_policy(False), (9, [0, 9], [17, 0]))
        self.assertEqual(rob.alternate_policy(True), (8, [0, 8], [0, 0]))

    def test_correlated_repeats(self):
        self.assertEqual(rob.paired_bounds(self.pool),
                         (F(13958643712, 5**15), F(33822867456, 5**15)))
        self.assertEqual(rob.unrestricted_bounds(self.pool), (0, F(32156, 4095)))

    def test_rounded_zeros(self):
        with (rep.DATA/'sensitivity.csv').open() as f:
            rows = list(csv.DictReader(f))
        counts = [0]*3
        for i, row in enumerate(rows):
            p = F(i, 100)
            exact = [result[1] for result in continuation.extrema(rep.HIST, self.pool, p)]
            exact.append(continuation.mean_only(rep.HIST, p))
            for j, key in enumerate(('lower', 'upper', 'mean_only')):
                printed = F(row[key])
                self.assertEqual(printed, round(exact[j], 12))
                counts[j] += (printed == 0 and exact[j] > 0)
        self.assertEqual(counts, [24, 23, 22])

    def test_decision_example(self):
        data = json.loads((rep.DATA.parent/'examples/decision-v1.json').read_bytes())
        ids = data['task_order']
        self.assertEqual(len(set(ids)), 15)
        self.assertEqual(data['eligible_mask'], '1'*len(ids))
        b, y, rule = data['incumbent'], data['candidate'], data['screen']
        for arm in (b, y):
            bits = arm['outcomes_by_repeat']
            self.assertEqual(len(arm['repeat_order']), len(bits))
            self.assertEqual(arm['valid_masks'], ['1'*15]*len(bits))
            self.assertEqual(arm['denominator'], sum(map(len, bits)))
            self.assertEqual(arm['passes'], ''.join(bits).count('1'))
        tasks = tuple(map(''.join, zip(*b['outcomes_by_repeat'])))
        self.assertEqual(tasks, decision.base)
        self.assertEqual([s.count('1') for s in tasks], b['passes_by_task'])
        self.assertEqual(y['outcomes_by_repeat'], [decision.proposals['A']])
        losses, possible = decision.audit(tasks, y['outcomes_by_repeat'][0])
        self.assertEqual(list(losses), rule['losses_by_repeat'])
        self.assertTrue(possible and losses[0] >= rule['loss_threshold'] == 3)
        self.assertEqual(rule['action'], 'stop')
        self.assertIsNone(data['final_result'])


class PackageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = shutil.copytree(rep.DATA, Path(tmp.name)/'data')

    def test_unexpected_input_preserves_all_bytes(self):
        (self.root/'rounds.csv').write_bytes(b'irreplaceable')
        for name in ('extra.csv', '.DS_Store', 'old.checksums'):
            path = self.root/name
            path.write_bytes(b'unrelated')
            before = {p.name: p.read_bytes() for p in self.root.iterdir()}
            for op in (rep.verify, rep.build):
                with self.assertRaisesRegex(ValueError, 'Inventory'):
                    op(self.root)
                self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})
            path.unlink()

    def test_missing_or_linked_input(self):
        path = self.root/'rounds.csv'
        path.unlink()
        with self.assertRaisesRegex(ValueError, 'Inventory'):
            rep.build(self.root)
        try:
            path.symlink_to(rep.DATA/'rounds.csv')
        except OSError:
            self.skipTest('Symlink creation unavailable')
        for op in (rep.verify, rep.build):
            with self.assertRaisesRegex(ValueError, 'regular file'):
                op(self.root)

    def test_corrupt_manifest_and_lf_repair(self):
        sums = self.root/'SHA256SUMS'
        sums.write_bytes(sums.read_bytes().replace(b'\n', b'\r\n'))
        with self.assertRaisesRegex(ValueError, 'Mismatch: SHA256SUMS'):
            rep.verify(self.root)
        rep.build(self.root)
        for name in rep.FILES:
            raw = (self.root/name).read_bytes()
            self.assertNotIn(b'\r', raw)
            self.assertEqual(raw, (rep.DATA/name).read_bytes())

    def test_figure_tracks_inputs(self):
        source = self.root/'sensitivity.csv'
        self.assertEqual(plot.render(source), plot.OUTPUT.read_bytes())
        source.write_bytes(source.read_bytes().replace(b'0.256959600811', b'0.432156789123'))
        changed = plot.render(source)
        self.assertEqual(changed.count(b'(20,0.432157)'), 3)
        self.assertIn(b'0.432 to 0.898', changed)
        self.assertNotIn(b'0.257 to 0.898', changed)
