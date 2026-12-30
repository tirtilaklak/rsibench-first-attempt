# Which four stopped edits should get another 120 attempts?

**Musa Emin Ozdem · Recursive self-improvement**

Nine edits in [RSIBench Table 13](https://arxiv.org/pdf/2612.41450v1#page=27) stopped after one repeat. Suppose a team can afford to finish four outside the search. If the goal is to find training wins and the team has only the [round totals](../../data/rounds.csv), start with **rounds 9 and 19** at 11/15, then **6 and 10** at 10/15. If the goal is to estimate how often the screen missed a winner, draw a representative sample instead.

This recommendation assumes every remaining attempt has the same chance of passing, independently within each edit. The table gives no estimate of that chance. Each row below is a hypothetical scenario. We hold the original edits fixed and assume all 15 tasks yield valid binary results on all three repeats. Finishing an edit costs 30 attempts.

| Assumed pass rate | Expected wins among the four highest scores | Expected wins for four drawn uniformly without replacement | Largest expected gain from knowing the missing task records |
| ---: | ---: | ---: | ---: |
| 75% | 0.079–0.255 | 0.038–0.132 | 0 |
| 80% | 0.243–0.717 | 0.114–0.399 | 0.000155 |
| 90% | 1.344–2.858 | 0.613–2.062 | 0.231 |
| 95% | 2.459–3.802 | 1.103–3.351 | 0.723 |

The last column compares two choices in the **same** possible history. Both selectors know the assumed rate. One also knows which tasks the incumbent and each challenger passed before the stop. Neither sees future results. The gap measures expected wins the first selector could miss. It can be much smaller than the width of either range.

## How a lower score can be worth more

A win under the [reference rule](../../README.md#which-decisions-might-change) requires at least 37/45 passes and improvements on two tasks. Every task the incumbent passed three times must still pass at least twice.

In one [constructed history](witnesses.csv), the incumbent was perfect on nine tasks. Every 9/15 edit passed all nine. Each 11/15 edit missed four of them and would need both remaining attempts to pass on each of those four. At an assumed 95% per attempt, a 9/15 edit has a 0.800 chance of winning under the full rule. An 11/15 edit has a 0.653 chance. The better-informed selector would choose all four 9/15 edits. The actual task records are unknown.

## How the comparison works

The [allocation table](allocations.csv) covers eight rates and every budget of one to nine complete edits. Each row gives the numbers chosen at 8, 9, 10 and 11 first passes. At every tested rate and budget, highest scores first maximizes the lower bound on expected wins and minimizes the largest shortfall among fixed selections. Ties are possible. We break equal first scores by round number. The comparison excludes adaptive selection and optimization over randomized policies.

We use the [4,979 compatible placements](../../data/coefficients.csv) and keep one of 109 incumbent profiles across all nine edits. For each placement, weight every winning completion with *d* misses by *p* to the power 30 − *d* times (1 − *p*) to the power *d*. At fixed incumbent, each edit can attain its own minimum or maximum independently of the other placements. Sum those values before taking extremes across incumbents. A uniform sample of four has four ninths of the expected wins of all nine in that history.

For the largest shortfall, use the lowest attainable probabilities for selected edits and the highest for the rest. Increasing a selected probability can help the informed selector by at most the same amount it helps the original selector. Increasing an unselected probability can only help the informed selector. Comparing the best equally sized subset at those extremes therefore gives a sharp bound. [Witnesses](witnesses.csv) give one attaining history per budget and rate. The profile and placement use the six incumbent counts and four challenger counts [defined in the study](../../README.md#constructed-histories-and-completions).

These calculations value training wins only. Attempt costs can differ. Dependence between repeats [changes the estimates](../README.md). A new search could propose different edits. None of the 270 missing attempts was run here.

## Reproduce offline

From the repository root with Python 3.11, run `python3 -B followup/decision/check.py`. It checks the coefficients by enumerating missed positions and compares the recommended selections against every alternative set of round IDs. It also verifies the constructed histories. Run `python3 -B followup/decision/allocation.py` to replace both CSVs. The code compares integers before rounding output to 12 significant digits.

OpenAI Codex prepared the analysis, code and draft. No independent human review is claimed.
