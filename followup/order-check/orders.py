"""Enumerate common incumbent orders compatible with anonymized summaries."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path


def read_record(text):
    """Reject ambiguous exports instead of silently keeping the last duplicate key."""
    def unique(items):
        obj = {}
        for key, value in items:
            if key in obj:
                raise ValueError('Duplicate field in the input record')
            obj[key] = value
        return obj
    data = json.loads(text, object_pairs_hook=unique)
    required = {'first', 'totals', 'second', 'candidates'}
    if type(data) is not dict or not required <= set(data) <= required | {'observed'}:
        raise ValueError('Use the fields in example.json and optional observed')
    if 'observed' in data and type(data['observed']) is not str:
        raise ValueError('Omit observed or supply a string')
    return data


def outcomes(first, totals, second, candidates, observed=None):
    """Return (reopened, newly stopped) -> number of orders. No probability model."""
    def valid(mask):
        return type(mask) is str and len(mask) == 15 and set(mask) <= {'0', '1'}

    if not valid(first) or type(totals) is not str or len(totals) != 15 or set(totals) - set('0123'):
        raise ValueError('Expected 15 incumbent first outcomes and 15 three-repeat task totals')
    if type(second) is not int or not 0 <= second <= 15:
        raise ValueError('Expected an integer second-repeat total between 0 and 15')
    if type(candidates) is not list or not candidates or not all(map(valid, candidates)):
        raise ValueError('Expected a nonempty list of 15-bit challenger first outcomes')
    remaining = [int(x) - int(y) for x, y in zip(totals, first)]
    if set(remaining) - {0, 1, 2}:
        raise ValueError('Impossible task history')
    fixed = {i for i, n in enumerate(remaining) if n == 2}
    free = {i for i, n in enumerate(remaining) if n == 1}
    if observed is not None:
        if type(observed) is not str or len(observed) != 15 or set(observed) - set('01?'):
            raise ValueError('Expected 15 second-repeat observations using 0, 1 or ?')
        for i, result in enumerate(observed):
            if result == '?':
                continue
            if i not in free and (i in fixed) != (result == '1'):
                raise ValueError('Observation contradicts the task total')
            free.discard(i)
            if result == '1':
                fixed.add(i)
    if not len(fixed) <= second <= len(fixed) + len(free):
        raise ValueError('Impossible column total')
    incumbent = {i for i, b in enumerate(first) if b == '1'}
    misses = [{i for i, b in enumerate(c) if b == '0'} for c in candidates]
    stops = [len(incumbent & m) >= 3 for m in misses]
    counts = Counter()
    for extra in combinations(sorted(free), second - len(fixed)):
        passed = fixed.union(extra)
        new = [len(passed & m) >= 3 for m in misses]
        counts[sum(a and not b for a, b in zip(stops, new)),
               sum(b and not a for a, b in zip(stops, new))] += 1
    return counts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path, help='local JSON file, see example.json')
    args = parser.parse_args()
    try:
        totals = outcomes(**read_record(args.record.read_text(encoding='utf-8')))
    except ValueError as error:
        parser.error(str(error))
    print('reopened,new_stops,changed_decisions,net_attempts,compatible_orders')
    for (opened, closed), count in sorted(totals.items()):
        print(opened, closed, opened+closed, 30*(opened-closed), count, sep=',')
