"""Worst-case disclosure costs conditional on the two published flows."""
from math import comb
import csv
from pathlib import Path

here = Path(__file__).resolve().parent
with (here / "equal-counts.csv").open(newline="") as src:
    table = list(csv.DictReader(src))
if len(table) != 10:
    raise ValueError("Expected zero through nine exchanges")


def queries(group, changes):
    # For a fixed count, the last unknown bit is forced. In the interior,
    # an adversary may leave one 0 and one 1 until the last two positions.
    if not 0 < changes < group:
        return 0
    if comb(group - 2, changes - 1) < 1:
        raise ValueError("Cannot leave two distinct answers")
    return group - 1


for k, row in enumerate(table):
    count = comb(9, k) * comb(17, k)
    if int(row["reopened_each"]) != k or int(row["new_stops_each"]) != k or int(
            row["possible_schedules_across_constructions"]) != count:
        raise ValueError("Check published cells")
    bits = (count - 1).bit_length()
    asks = queries(9, k) + queries(17, k)
    if k == 5 and (bits, asks) != (20, 24):
        raise ValueError("Check the five-exchange bound")
    print(k, "exchanges:", count, "schedules,", bits, "index bits,", asks, "individual queries")
