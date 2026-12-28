"""Construct a hypothetical binary panel for every row of RSIBench Table 13.

These panels show feasibility. They do not recover the experiments. Each string
contains the three outcomes for one task, in order, or just one for an early stop.
"""

from typing import NamedTuple

from rule import CELLS, N, _tasks


# (repeats, candidate passes, incumbent passes out of 45, reason) in round order.
# Based on arXiv:2612.41450v1, p. 27. Assumes complete binary coverage.
TABLE = (
    (3, 32, 32, "mean"),
    (3, 30, 32, "veto"),
    (3, 34, 32, "accept"),
    (3, 36, 34, "accept"),
    (3, 36, 36, "mean"),
    (1, 10, 36, "stop"),
    (3, 34, 36, "mean"),
    (3, 35, 36, "veto"),
    (1, 11, 36, "stop"),
    (1, 10, 36, "stop"),
    (3, 34, 36, "veto"),
    (3, 35, 36, "veto"),
    (3, 31, 36, "veto"),
    (3, 35, 36, "mean"),
    (3, 34, 36, "veto"),
    (3, 36, 36, "veto"),
    (1, 9, 36, "stop"),
    (3, 35, 36, "mean"),
    (1, 11, 36, "stop"),
    (1, 9, 36, "stop"),
    (3, 34, 36, "veto"),
    (3, 36, 36, "veto"),
    (3, 32, 36, "veto"),
    (1, 9, 36, "stop"),
    (3, 31, 36, "veto"),
    (3, 34, 36, "veto"),
    (3, 34, 36, "few"),
    (1, 9, 36, "stop"),
    (1, 8, 36, "stop"),
    (3, 33, 36, "veto"),
)


class Round(NamedTuple):
    incumbent: tuple
    candidate: tuple


def _check(rows, lengths):
    if len(rows) != N or not all(isinstance(r, str) and len(r) in lengths
                                 and set(r) <= {"0", "1"} for r in rows):
        raise ValueError("Malformed outcome panel")


def describe(row):
    """Apply the published tests in controller order to one recorded panel."""
    b, c = row
    _check(b, (3,))
    _check(c, (1, 3))
    k = len(c[0])
    _check(c, (k,))
    before = [x.count("1") for x in b]
    after = [x.count("1") for x in c]
    lost = sum(x[0] > y[0] for x, y in zip(b, c))
    if lost >= 3:
        if k != 1:
            raise ValueError("Screen failure recorded with extra attempts")
        reason = "stop"
    elif k != 3:
        raise ValueError("Missing attempts after passing the screen")
    elif any(x == 3 and y <= 1 for x, y in zip(before, after)):
        reason = "veto"
    elif sum(x < y for x, y in zip(before, after)) < 2:
        reason = "few"
    elif sum(after) <= sum(before):
        reason = "mean"
    else:
        reason = "accept"
    return k, sum(after), sum(before), reason


def validate(history, profile):
    """Reject any broken inheritance, incompatible row or wrong profile."""
    history = tuple(history)
    _tasks(profile)
    if len(history) != len(TABLE):
        raise ValueError("Expected 30 rounds")
    inherited = history[0].incumbent
    for j, (row, expected) in enumerate(zip(history, TABLE), start=1):
        if row.incumbent != inherited or describe(row) != expected:
            raise ValueError(f"Inconsistent round {j}")
        if expected[3] == "accept":
            inherited = row.candidate
    actual = [(x.count("1"), int(x[0])) for x in inherited]
    if tuple(actual.count(z) for z in CELLS) != tuple(profile):
        raise ValueError("Wrong final incumbent profile")


def witness(profile, stopped=None):
    """Build a 30-round history. Optional stopped maps round to six hit counts.

    For each early stop, hit counts give candidate first successes in each
    incumbent cell, in CELLS order. Omitted rounds use a valid default.
    """
    profile = tuple(profile)
    _tasks(profile)
    if stopped is None:
        stopped = {}
    supplied = {i for i, (k, _, _, _) in enumerate(TABLE, start=1) if k == 1}
    if any(type(i) is not int or i not in supplied for i in stopped):
        raise ValueError("Unexpected round in stopped")
    final = tuple(s for n, s in zip(profile, ("000", "010", "100", "011", "110", "111"))
                  for _ in range(n))
    perfect = [i for i, x in enumerate(final) if x == "111"]
    partial = [i for i, x in enumerate(final) if x != "111"]
    # Every compatible panel has 6–12 perfect tasks and at least 3 others.
    def change(panel, idx, value):
        new = list(panel)
        for j in idx:
            new[j] = value
        return tuple(new)

    initial = change(final, perfect[:4], "110")
    r3 = change(final, perfect[2:4], "110")
    history = [
        Round(initial, change(r3, perfect[4:6], "110")),
        Round(initial, change(initial, perfect[4:5], "100")),
        Round(initial, r3),
        Round(r3, final),
    ]
    for j, (_, score, _, reason) in enumerate(TABLE[4:], start=5):
        if reason == "stop":
            if j in stopped:
                hits = tuple(stopped[j])
                if len(hits) != len(profile) or any(
                        type(h) is not int or not 0 <= h <= n
                        for h, n in zip(hits, profile)):
                    raise ValueError("Invalid first-hit counts")
                c = tuple(x for h, n in zip(hits, profile)
                          for x in ("1",) * h + ("0",) * (n - h))
            else:
                # At least the last four tasks were perfect, so screening fires.
                c = ("1",) * score + ("0",) * (N - score)
        else:
            if reason == "veto":
                c = change(final, perfect[:1], "100")
                c = change(c, perfect[1:1 + max(0, 34 - score)], "110")
                gains = max(0, score - 34)
            else:
                gains = 2 if reason == "mean" else 0
                c = change(final, perfect[:36 + gains - score], "110")
            for i in partial[:gains]:
                c = change(c, (i,), c[i].replace("0", "1", 1))
        history.append(Round(final, c))
    validate(history, profile)
    return tuple(history)
