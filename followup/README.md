# Would the last 30 attempts recover a winner?

Nine edits stopped early in [RSIBench Table 13](https://arxiv.org/pdf/2612.41450v1#page=27). Finishing all nine would cost 270 more scheduled attempts. The table gives no observed result for those attempts. **The number of wins depends on how often the new attempts pass and whether failures repeat on the same task.**

The [full sweep](sweep.csv) covers every whole percentage point from 0% through 100%. Each cell below gives the range of **expected wins out of nine** if we finish all nine outside the search. Both models assume independent tasks. The second gives each task one random outcome for both extra attempts. Neither model estimates a pass rate from the table.

| Assumed pass rate | Independent attempts | Both attempts on a task always agree |
| ---: | ---: | ---: |
| 0% | 0 | 0 |
| 50% | 0.000017–0.000065 | 0.00119–0.00467 |
| 70% | 0.023–0.082 | 0.097–0.252 |
| 75% | 0.085–0.298 | 0.229–0.548 |
| 80% | 0.257–0.898 | 0.457–1.108 |
| 85% | 0.651–2.255 | 0.859–2.092 |
| 90% | 1.379–4.640 | 1.520–3.683 |
| 95% | 2.481–7.539 | 2.538–6.018 |
| 100% | 4–9 | 4–9 |

With independent attempts, the upper bound first reaches one expected win at 81% on this grid. The lower bound reaches one at 88%. When repeats agree, those rates are 80% and 87%. Even an expectation of one leaves room for zero actual wins.

The calculation holds the incumbent fixed across the nine proposals. It varies which tasks each edit passed within the published totals. For each of 109 possible incumbent profiles, [the code](sweep.py) counts winning completions by the number of failed attempts or failed pairs. It weights each pattern by its probability before taking the extremes. The CSV rounds to 12 significant digits. The two models illustrate how dependence matters. Other patterns can give [wider ranges](../robustness.py).

## What the controller checks

The [public controller at f4801adeb15c1274b773211faae27c38a45e24ce](https://github.com/AgentExams/RSIBench/blob/f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/performance_gate.py#L415-L445) is the reference. The historical revision and replay history are unknown. Table 13 omits the eligibility and validity masks as well as the ordered task outcomes. We assume 15 common tasks with valid binary results on every scheduled attempt.

The screen stops an edit when it fails at least three tasks that the saved incumbent passed on the selected repeat. Swapping the incumbent repeat could reopen zero through nine edits for either alternative, at most 17 of the 18 comparisons across both. Each reopening permits 30 more attempts. To win, an edit must beat 36/45 and improve at least two task totals. It must also pass at least twice on each task the incumbent passed three times.

## Two hypothetical completions

Round 9 scored 11/15 and round 30 scored 33/45 under the assumed denominators. Both display 73.33%. Only round 9 had attempts left. The following construction starts with [example A](../examples/decision-v1.json), a synthetic 11/15 scorecard. It has four losses against the first saved repeat and zero against either alternative.

| Completion | Additional passes | Total | Improved tasks | Task 06 | Task 07 | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Loss](loss.json) | 26/30 | 37/45 | 3 | 1/3 | 3/3 | Veto |
| [Win](win.json) | 26/30 | 37/45 | 3 | 2/3 | 2/3 | Accept |

The incumbent passed both tasks every time. Moving one failure from task 06 to task 07 preserves the total and clears the veto. Neither completion reconstructs round 9.

## Reproduce the results offline

Run these commands from the repository root with Python 3.9 or later.

```sh
python3 -B followup/sweep.py
python3 -B followup/audit.py examples/decision-v1.json
python3 -B followup/audit.py examples/decision-v1.json followup/loss.json
python3 -B followup/audit.py examples/decision-v1.json followup/win.json
python3 -B -m unittest -v followup.test_followup
```

The tests compare all 101 independent rates against the original table and check the paired result at 80% by enumerating failed task sets. Both implementations came from the same agent workflow.

For a real stop, supply a private [decision-v1 record](../examples/) and optionally a completion in the format of [loss.json](loss.json). Keep IDs unique within a search. Preserve task order and mark reused outcomes. The completion's pass count and denominator cover only the 30 new attempts. Without it, the final result stays null. The checker enforces the stated rule on complete panels. It cannot authenticate an export or execute the upstream controller.

## Proposed test for a new search

Before collecting results, register the controller revision, task lists and masks. Fix the compute budget, random seed and sampling fraction. Save the model configuration and the order of candidate edits. This plan has yet to be registered or run.

Randomly assign one saved incumbent repeat per proposal before screening. Save the paired first outcomes and replay the other two screens. Select a random sample of stops regardless of whether a swap would reopen them. Finish those edits on the same 15 tasks outside the search history. Keep their outcomes hidden from the editor. Preserve missing cells and report any incomplete panels separately.

Compare searches at equal compute, including the cost of follow-up. Report full-rule training wins and separately measure gains on protected tasks per unit of compute. Record ties, changes in candidate order and wins lost to the alternative screen. If reopening consumes compute without improving protected results, publish that finding and retain the correction to the feedback.
