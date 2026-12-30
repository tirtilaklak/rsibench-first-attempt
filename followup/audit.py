"""Replay one complete-panel decision-v1 record with an optional held-out completion."""
import argparse
import json
from pathlib import Path

ALL = "1" * 15


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ids(values, size):
    return (isinstance(values, list) and len(values) == size
            and all(isinstance(x, str) and x.strip() for x in values)
            and len(set(values)) == size)


def scores(arm, n):
    require(ids(arm['repeat_order'], n), 'Repeat IDs missing or duplicated')
    require(arm['valid_masks'] == [ALL] * n, 'Incomplete validity masks')
    bits = arm['outcomes_by_repeat']
    require(isinstance(bits, list) and len(bits) == n and all(
        isinstance(x, str) and len(x) == 15 and not set(x)-set('01') for x in bits),
        'Expected 15 binary scores per repeat')
    totals = [col.count('1') for col in zip(*bits)]
    require(arm['passes'] == sum(totals) and arm['denominator'] == 15*n,
            'Reported score disagrees with outcomes')
    require(arm.get('passes_by_task', totals) == totals, 'Task totals disagree')
    return bits


def audit(record, extra=None):
    require(record['format'] == 'rsibench-first-attempt/decision-v1', 'Unknown format')
    require(ids(record['task_order'], 15) and record['eligible_mask'] == ALL
            and record['deferred_task_ids'] == [], 'Expected 15 eligible, aligned tasks')
    base, candidate = record['incumbent'], record['candidate']
    require(record['controller_reference'] and record['origin'] and base['id']
            and candidate['id'] and base['id'] != candidate['id'], 'Missing provenance')
    b = scores(base, 3)
    require(base['passes'] == 36, 'This replay assumes a 36/45 incumbent')
    c = scores(candidate, 1)
    screen = record['screen']
    columns = base['repeat_order']
    used = screen['incumbent_repeat_used']
    losses = [sum(x > y for x, y in zip(row, c[0])) for row in b]
    require(used in columns and screen['loss_threshold'] == 3
            and screen['requires_first_mean_gain'] is False, 'Different screen')
    require(screen['losses_by_repeat'] == losses and losses[columns.index(used)] >= 3
            and screen['action'] == 'stop' and record['final_result'] is None,
            'Inconsistent early stop')
    result = dict(origin=record['origin'], controller_reference=record['controller_reference'],
                  candidate=candidate['id'], losses=dict(zip(columns, losses)),
                  reopen=[k for k, n in zip(columns, losses) if n < 3],
                  required_extra_passes=37-candidate['passes'], final=None)
    if extra is None:
        return result
    require(extra['task_order'] == record['task_order'] and extra['id'] == candidate['id']
            and extra['incumbent_id'] == base['id'] and extra['origin']
            and extra['first_repeat'] == candidate['repeat_order'][0]
            and extra['first_outcomes'] == c[0], 'Mismatched follow-up')
    suffix = scores(extra, 2)
    require(extra['first_repeat'] not in extra['repeat_order'], 'Repeated first attempt')
    old = [x.count('1') for x in zip(*b)]
    new = [x.count('1') for x in zip(*(c + suffix))]
    gains = sum(x < y for x, y in zip(old, new))
    veto = [task for task, x, y in zip(record['task_order'], old, new) if x == 3 and y < 2]
    reason = ('veto' if veto else 'few' if gains < 2 else
              'mean' if sum(new) <= 36 else 'accept')
    result['final'] = dict(origin=extra['origin'], passes=sum(new), denominator=45,
                           improved_tasks=gains, veto_tasks=veto, tie=sum(new) == 36,
                           reason=reason)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('completion', nargs='?', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(json.loads(args.record.read_text()),
                               json.loads(args.completion.read_text()) if args.completion else None),
                         indent=2))
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.error(str(error))
