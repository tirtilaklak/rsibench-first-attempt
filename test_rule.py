"""Run with python3 -m unittest -v test_rule in the code directory."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb, factorial, prod
import unittest

import compatible
import independent
import rule


class CountTests(unittest.TestCase):
    def test_complete_profiles(self):
        qs = set(rule.profiles())
        self.assertEqual(len(qs), 109)
        size = 0
        for q in qs:
            self.assertEqual(sum(q), 15)
            self.assertEqual(q[1] + q[2] + 2 * (q[3] + q[4]) + 3 * q[5], 36)
            # Two possible orders of the last two trials in 010 and 110.
            size += factorial(15) // prod(factorial(n) for n in q) * 2**(q[1] + q[4])
        self.assertEqual(size, comb(45, 36))

    def test_small_panels_exhaustively(self):
        # Compare the DP with every 3-task, 3-attempt binary candidate.
        # All 6^3 incumbent cell sequences occur.
        for tasks in product(rule.CELLS, repeat=3):
            out = Counter()
            for trial in product((0, 1), repeat=9):
                s = [sum(trial[i:i + 3]) for i in range(0, 9, 3)]
                gain = sum(b < c for (b, f), c in zip(tasks, s))
                veto = any(b == 3 and c < 2 for (b, f), c in zip(tasks, s))
                loss = sum(f and not trial[3 * j] for j, (b, f) in enumerate(tasks))
                out[sum(trial), min(gain, 2), veto, loss] += 1
            self.assertEqual(rule._counts_by_state(tasks), out)

    def test_partition_and_analytic_screen(self):
        for q in rule.profiles():
            yes, no = rule.counts(q), rule.counts(q, False)
            f = q[2] + q[4] + q[5]
            for s in range(46):
                for table in (yes, no):
                    self.assertEqual(sum(v[s] for v in table.values()), comb(45, s))
                # Choose j failures among f protected positions and any
                # remaining failures in the other slots.
                n = sum(comb(f, j) * comb(45 - f, 45 - s - j)
                        for j in range(3, min(f, 45 - s) + 1))
                self.assertEqual(yes["stop"][s], n)
                self.assertEqual(no["stop"][s], 0)
                for r in ("veto", "few", "mean", "accept"):
                    self.assertLessEqual(yes[r][s], no[r][s])
                if s <= 36:
                    self.assertEqual(no["accept"][s], 0)
                if s >= 44:
                    self.assertEqual(yes["accept"][s], comb(45, s))

    def test_extremes_and_order(self):
        before = (0, 0, 0, 9, 0, 6)
        after = (0, 0, 0, 0, 9, 6)
        self.assertEqual(rule.probabilities(before, "0")["accept"], 0)
        self.assertEqual(rule.probabilities(after, "1")["accept"], 1)
        self.assertEqual(rule.counts(before, False), rule.counts(after, False))
        a = rule.probabilities(before, ".8")
        b = rule.probabilities(after, Fraction(4, 5))
        self.assertAlmostEqual(float(a["accept"] - b["accept"]), .10524031993515086)
        self.assertEqual(a["lost"], a["unscreened"] - a["accept"])
        self.assertEqual(a["reject26"], (1 - a["accept"])**26)

    def test_bad_inputs(self):
        for bad in ((0, 0, 9, 0, 6), (0, 0, 0, 8, 0, 6), (0, 0, 0, 8, 0, 7),
                    (0, 0, 0, -1, 10, 6), (0, 0, 0, 8, True, 6)):
            with self.assertRaises(ValueError):
                rule.counts(bad)
        valid = next(rule.profiles())
        with self.assertRaises(ValueError):
            rule.counts(valid, "False")
        for p in ("-0.01", "1.01", "nan", "0.8%", True, .8):
            with self.assertRaises((ValueError, TypeError)):
                rule.probabilities(valid, p)


class WitnessTests(unittest.TestCase):
    def test_all_profiles(self):
        for q in rule.profiles():
            hist = compatible.witness(q)
            rows = tuple(compatible.describe(row) for row in hist)
            self.assertEqual(rows, compatible.TABLE)

    def test_incorrect_history(self):
        q = (0, 0, 4, 0, 1, 10)
        history = list(compatible.witness(q))
        with self.assertRaises(ValueError):
            compatible.validate(history[:-1], q)
        with self.assertRaises(ValueError):
            compatible.validate(history, (3, 0, 0, 0, 0, 12))
        with self.assertRaises(ValueError):
            compatible.witness(q, {1: (0, 0, 0, 0, 0, 0)})
        # Break inheritance without changing the incumbent total.
        damaged = history.copy()
        b, c = damaged[4]
        damaged[4] = compatible.Round(b[::-1], c)
        with self.assertRaises(ValueError):
            compatible.validate(damaged, q)
        # Keep the printed tie in R5 but replace its reason by too few gains.
        damaged[4] = compatible.Round(b, b)
        with self.assertRaises(ValueError):
            compatible.validate(damaged, q)
        # Retain every score but scramble the timing of differently scored rows.
        damaged = history.copy()
        damaged[5], damaged[8] = damaged[8], damaged[5]
        with self.assertRaises(ValueError):
            compatible.validate(damaged, q)

    def test_bad_screen_records(self):
        b = ("111",) * 12 + ("000",) * 3
        with self.assertRaises(ValueError):
            compatible.describe(compatible.Round(b, ("1",) * 11 + ("0",) * 4))
        with self.assertRaises(ValueError):
            compatible.describe(compatible.Round(b, ("011",) * 15))
        with self.assertRaises(ValueError):
            compatible.describe(compatible.Round(b, ("0",) * 14 + ("01x",)))
        with self.assertRaises(ValueError):
            compatible.describe(compatible.Round(b, ("0",) * 14 + ("011",)))
        # A tied first mean, zero flips and a full win are compatible.
        c = ("111",) * 12 + ("011",) * 3
        self.assertEqual(compatible.describe(compatible.Round(b, c)),
                         (3, 42, 36, "accept"))

    def test_swaps(self):
        q = (0, 0, 4, 0, 1, 10)
        miss = {8: (0, 0, 4, 0, 1, 2), 9: (0, 0, 4, 0, 0, 2),
                10: (0, 0, 4, 0, 0, 1), 11: (0, 0, 4, 0, 0, 0)}
        hits = {j: tuple(a - d for a, d in zip(q, miss[m]))
                for j, (k, m, b, r) in enumerate(compatible.TABLE, 1) if k == 1}
        for stopped, expected in ((None, 0), (hits, 17)):
            hist = compatible.witness(q, stopped)
            count = 0
            for b, c in hist[4:]:
                if len(c[0]) != 1:
                    continue
                for j in (1, 2):
                    count += sum(x[j] > y[0] for x, y in zip(b, c)) < 3
            self.assertEqual(count, expected)


class ContinuationTests(unittest.TestCase):
    def test_vectors(self):
        raw, collapsed, lower, upper = independent.frontiers()
        self.assertEqual((raw, collapsed), (7551, 4979))
        self.assertEqual(lower, [(4, 84, 828, 5092, 13122), (9, 172, 1400, 4788, 11646)])
        self.assertEqual(upper, [(9, 268, 3384, 15504, 50144)])
        p = Fraction(4, 5)
        self.assertEqual(min(independent.expectation(c, p) for c in lower),
                         Fraction(239312276999213416448, 931322574615478515625))
        self.assertEqual(independent.expectation(upper[0], p),
                         Fraction(167317733356068667392, 186264514923095703125))


if __name__ == "__main__":
    unittest.main()
