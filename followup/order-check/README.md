# An unchanged budget can hide 18 different decisions

**Musa Emin Ozdem · ScienceToStartup · 30 December 2026**

Suppose a benchmark team changes which saved attempt it uses to screen edits. The same number of edits earn another 30 attempts. Did the change matter?

In rounds 5–30 of [RSIBench Table 13](https://arxiv.org/pdf/2612.41450v1#page=27), **the same budget allows anywhere from zero to 18 changed decisions, in pairs**. In the largest exchange, all nine early stops reopen and nine of the 17 completed edits stop early. The team still schedules 900 attempts across those 26 edits. Only eight edits keep their place in the group of 17.

These are exact possibilities under the assumptions below. The table cannot tell us which edits would switch. No one ran the missing attempts here.

**[What if the maintainer knows how many edits changed each way?](identities.md)** In a second synthetic example, two replays each reopen five edits and newly stop five. They still disagree on 18 decisions. Each replay stops nine edits and the two lists have no round in common. The test now checks every round number in the earlier example as well.

## Two ways to read the same totals

We use the [loss screen](https://github.com/AgentExams/RSIBench/blob/f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/performance_gate.py#L415-L445) from the original [study](https://doi.org/10.5281/zenodo.25708582). Each challenger makes one attempt on each of 15 tasks. A loss means the incumbent passed a task and the challenger failed it. Three or more losses stop the evaluation. Otherwise the challenger gets two more attempts on every task. Assume complete binary results and no extra first-mean condition. Keep the incumbent and the proposed edits fixed after round four. Replay the screen using the second saved incumbent attempt in place of the first.

Here is a synthetic incumbent. Each digit records one attempt in order, with 1 for a pass. The only changes are on tasks 4 and 9.

| Task | History A | History B |
| --- | --- | --- |
| 1 | 011 | 011 |
| 2, 3, 5, 6 | 101 | 101 |
| 4 | 101 | 110 |
| 7, 8 | 110 | 110 |
| 9 | 110 | 101 |
| 10–15 | 111 | 111 |

Both histories give the incumbent 14, 10 and 12 passes by repeat. Every task retains its total and its first outcome. We also keep **all the challenger records after round four identical** between histories.

- In the [constructed round 9](example.csv), the challenger misses tasks 2, 9, 10 and 11. It loses all four on the first comparison. The second attempt gives it three losses in A and two in B. Only B reopens the edit.
- In the constructed round 5, the challenger misses tasks 1, 4 and 10 on its first try. It loses two against the first column. The second column gives it two losses in A and three in B. Only B stops the edit.

In A the switch changes no decisions. In B it changes 18. Both histories reproduce the published scores and first stated reasons for all 30 rounds under the original screen. The previous [17-of-18 bound](../../README.md#which-decisions-might-change) counts only early stops across **two** alternative columns. This check counts changes in both directions for **one** alternative.

## Why the bounds are sharp

If *r* edits reopen and *s* completed edits stop, the attempt count changes by 30 × (*r* − *s*). An unchanged count requires *r* = *s*. Since there were nine early stops, at most 18 decisions can change. Even in that case, actual costs could differ.

The [construction](check.py) realizes all [180 pairs of counts](bounds.csv) with *r* from 0 through 9 and *s* from 0 through 17. It assigns each selected edit a first result that crosses the threshold. The remaining edits keep their original decision. Each pair has its own synthetic candidate records shared by A and B. Without a budget constraint, the change ranges from 510 fewer attempts to 270 more.

As an exploratory check, freeze the [equal-budget example](example.json). Eight tasks have one pass left across repeats two and three. Five must fail on repeat two, giving [56 possible orders](alignments.csv). Of those, 25 leave the screen unchanged and one exchanges nine edits each way. These counts carry no probability weights.

## How much of the missing order would settle the question?

The 56 orders in the synthetic example give **nine different schedules** for the 26 edits. A schedule records which edits stop, including the identities of edits that exchange places. A single total can hide those differences.

Suppose a maintainer must choose in advance which second-repeat results to recover. Six task results can settle every decision here. Only two choices of six work for every possible order.

- Tasks 2, 3, 4, 5, 6 and 9
- Tasks 3, 4, 5, 6, 7 and 8

### Why those two sets?

In the [26 synthetic edits](example.json), exactly three of tasks 2 through 9 pass on repeat two. The other seven passes are fixed. To reconstruct the schedule, ask five yes-or-no questions about the three uncertain passes.

- Did task 4 pass? This determines nine edits.
- Did 2 or 9 pass? This determines two.
- Did any of 2, 9 or 3 pass? This determines another two.
- Did any of 2, 9, 3 or 5 pass? This determines four.
- Did any of 2, 9, 3, 5 or 6 pass? This determines one.

The other eight edits never stop. The last four questions form a chain. Once the answer is yes, every longer list also gives yes. Each of the four possible first yeses can occur with or without task 4. If all four answers are no, the three passes must be 4, 7 and 8. That makes nine schedules.

To leave two tasks hidden, trading a pass between them must always leave the answers unchanged. Only 2 and 9, or 7 and 8, meet that test. To check it, hold two passes fixed on other tasks and trade the third between the hidden pair. The [program](disclosure.py) finds a schedule change for each of the other 26 pairs. Every group of three hidden tasks contains such a pair, so five fixed checks cannot suffice.

The [calculation](disclosure.py) checks [all 256 subsets](disclosure.csv) of the eight ambiguous tasks. For each subset, group orders that agree on all the recovered results. The subset works if every group has one schedule. As a cross-check, each pair of orders with different schedules must disagree on at least one recovered task.

This exploratory check was added on 1 January 2027. It uses only the fixed synthetic candidate records. It does not establish how many results a maintainer would need in RSIBench. The calculation considers sets chosen in advance.

## Check an export locally

If the ordered results exist, save paired losses for **every** edit, including the completed ones. Report how many changed in each direction and keep the round lists locally. The two counts alone can hide different decisions. With only partial records, the local tool can enumerate the possibilities. Each task has zero, one or two passes left after the first repeat. Only tasks with one pass left have an unresolved order. The tool assigns enough of those passes to the second column to match its recorded total, using the same column for every edit.

From the repository root with Python 3.11, run

```sh
python3 -B followup/order-check/check.py
python3 -B followup/order-check/test_orders.py
python3 -B followup/order-check/disclosure.py
python3 -B followup/order-check/identities.py
python3 -B followup/order-check/orders.py followup/order-check/example.json
```

For another fixed incumbent, copy the [synthetic input](example.json) locally. In the same task order, supply the incumbent's 15 first results as `first` and its 15 three-attempt task totals as `totals`. Set `second` to the integer number of passes on repeat two. In `candidates`, include each challenger's 15 first results, including repeated patterns. Optionally add `observed` with 15 characters for the second incumbent repeat. Use `1` for a pass, `0` for a failure and `?` for an unknown result. For example, `?00000??1??????` reveals the first set of six outcomes in history A. Those six entries imply zero changes. Use `?00100??0??????` for history B. The same six task positions then imply nine reopened edits and nine new stops. Both histories schedule 900 attempts. The test suite checks each partial input against its full second repeat. The tool rejects results that contradict task totals or the repeat total. Exclude identifiers. The program reports only counts. It checks the screen under the stated assumptions. It cannot authenticate records or infer which reopened edits would win.

[Local plan](plan.md) · [Source rounds](../../data/rounds.csv) · [Original validation code](../../compatible.py). The historical controller revision and ordered records remain unknown. OpenAI Codex prepared this analysis and code. The synthetic histories provide a mathematical check. They have no independent human review.

*1 January 2027. GPT-6.2 Sol and GPT-6.1 Terra reviewed selected passages and calculations. These automated checks add no independent human observations.*

## How much would a maintainer need to record?

Assume we know the nine original stops among 26 rounds and have no further constraints on their identities. Knowing that five edits reopened and five others stopped leaves **779,688 possible stop lists** across the synthetic constructions. A fixed-length index into the lists takes 20 bits, since 19 bits allow only 524,288 choices. That index assumes both teams know the same ordering, the original list and the two counts.

What if the only available question is whether a particular edit stopped? In the worst case it takes **24 questions**. Within the original nine stops, ask about eight and infer the last from the count. Within the other 17, ask about 16. Each group can keep a yes and a no unresolved until only two edits remain. Asking about the other group cannot settle their identities.

The 24 counts individual questions, not storage bits. For this example a 26-bit mask in round order is easier to exchange. Two teams can compare it directly and locate every changed decision. To judge an edit, keep its stable identifier and both paired losses as well. This is a conditional bound across constructed histories. It does not recover the historical order or imply that every list is possible for one fixed underlying record.

Run `python3.11 -IBO decision_check.py` in this folder for the [offline calculation](decision_check.py). This exploratory check uses existing records. OpenAI Codex prepared it for Musa Emin Ozdem with input from GPT-6.2 Sol and GPT-6.1 Terra.

### Reuse check

The decoder now rejects an extra character in a task total and nonbinary candidate flags. A second check requires the exact set of 56 alignment keys. A duplicate can no longer take the place of a missing alignment while preserving the count. The released counts are unchanged.
