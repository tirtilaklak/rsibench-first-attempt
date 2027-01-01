# Five edits reopened, five stopped. Which five?

**Musa Emin Ozdem · ScienceToStartup · 1 January 2027**

Suppose a maintainer changes which saved attempt screens a proposed edit. Two teams reconstruct the result from the same published table. Both report five reopened edits, five new stops and a budget of 900 attempts. Can the maintainer use either report to decide which edits to retest?

**The two reports can disagree on 18 of 26 decisions.** In this synthetic example, the two lists of nine stopped edits have no round in common. The teams would agree to continue testing only eight edits.

| Screen | Rounds stopped | Reopened since the first screen | Newly stopped |
| --- | --- | ---: | ---: |
| First repeat | 6, 9, 10, 17, 19, 20, 24, 28, 29 | — | — |
| Second repeat in A | 5, 7, 8, 11, 12, 20, 24, 28, 29 | 5 | 5 |
| Second repeat in B | 6, 9, 10, 17, 23, 25, 26, 27, 30 | 5 | 5 |

## What would happen to round 6?

In the [constructed record](five-each.csv), round 6 misses tasks 2, 3, 4, 10 and 11. The incumbent passed all five on the first repeat. Its second repeat passes only 10 and 11 among those five in A, and 4, 10 and 11 in B. A challenger stops at three paired losses. The same edit would receive 30 more attempts in A and stop in B.

The two histories share all the challenger records in rounds 5–30. They differ only in which incumbent attempt passed on tasks 4 and 9. On each task we swap repeats two and three. Each task keeps its pass count. Each incumbent repeat keeps its total. Both histories reproduce the original scores and decisions in [Table 13](https://arxiv.org/pdf/2612.41450v1#page=27) under the [loss screen](https://github.com/AgentExams/RSIBench/blob/f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/performance_gate.py#L415-L445) and [assumptions of the original check](README.md#two-ways-to-read-the-same-totals).

This example uses a **new set of synthetic challenger records**. The historical controller revision and ordered outcomes remain unknown. We hold the proposed edits and incumbent fixed after round four. We make no claim about wins or how the search would have continued.

## How much can the lists differ?

Let each replay reopen *k* of the nine original stops and stop *k* of the 17 original completions. In a group of *n* rounds, two lists of *k* rounds can disagree on at most 2 × min(*k*, *n* − *k*) memberships. The lists can be disjoint until they need more than half the group. After that, count their omissions instead.

Add this bound for the groups of nine and 17. With five changes each way, the two replays can disagree on eight original stops and ten original completions. At nine changes each way they must agree to reopen every original stop, so the maximum falls to 16. The [table for all ten values of k](equal-counts.csv) gives the two lists attaining each maximum.

For each round, the [program](identities.py) builds a shared challenger for each possible pair of second-repeat decisions. It first tests four histories where every edit gets the same pair of decisions. Under the original rules, nine edits stop at the screen and the other 17 fail a later test. None replaces the incumbent in rounds 5–30. We can therefore mix the four choices across those rounds. The program rechecks both 30-round histories for each maximum.

Across these constructions, choosing *k* of nine and *k* of 17 gives 779,688 possible lists when *k* is five. Summing over *k* gives 3,124,550, the number of ways to choose nine of 26. Different pairs of lists can require different synthetic challenger records. These counts carry no probability weights.

## A smaller check when the challenger records are fixed

The [earlier worked example](example.json) uses a single set of challenger records. Its [56 possible incumbent orders](stops.csv) give nine schedules and eight different stop totals. Only a total of nine leaves two possibilities. Of the 26 orders that stop nine edits, 25 keep the original list. One replaces the entire list. If you know this example had nine stops, the incumbent’s second result on task 4 settles which list you have. A pass selects the replacement list.

The earlier test checked that five questions predicted the right count. It now checks every round number. A separate calculation starts with the [CSV records](example.csv), scans the 256 possible pass patterns on tasks 2–9 and keeps the 56 with three passes. It agrees on all 1,456 decisions. Tests swap each stopped edit with each continuing edit in turn. All 8,164 wrong lists preserve the stop count and fail the new identity check. The original results stand.

For a real audit, keep a stable local key for each edit and record its paired losses under both screens. Report the two directions of change. Retain the lists so the team can tell which decisions to revisit.

## Reproduce offline

From the repository root with Python 3.11, run

```sh
python3 -IBO followup/order-check/identities.py
python3 -IBO followup/order-check/disclosure.py
python3 -IBO followup/order-check/test_orders.py
```

This exploratory analysis extends the [original plan](plan.md). GPT-6.2 Sol identified the count-only check. OpenAI Codex prepared the constructions and tests. This check used no new human judgments.
