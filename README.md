# What the First Attempt Decides in RSIBench

**Musa Emin Ozdem** · ScienceToStartup · [ORCID](https://orcid.org/0009-0002-9130-9101)

[NIH contributors to the paper](CREDITS.md)

**[Try a two-minute decision](https://sciencetostartup.com/research/tools/participate/early-stopping/)** Would this edit pass the gate? This voluntary exercise uses a fictional case. Adults may try it once and keep their answer private.

**[Which five edits reopened?](followup/order-check/identities.md)** Two synthetic schedules reopen five edits and add five stops at the same budget. The lists of nine stopped edits can be disjoint. The published totals alone cannot tell a maintainer which edits to retest.

**[How much can the screen change at the same cost in attempts?](followup/order-check/)** With 900 scheduled attempts, changing the saved repeat could reopen nine edits and stop nine others. Two synthetic histories match all 30 rounds. One changes no decisions and the other changes 18 of 26.

Round 9 and round 30 both show 73.33% in [RSIBench Table 13](https://arxiv.org/pdf/2612.41450v1#page=27). The first edit still had 30 untried attempts. The second had used its entire budget. How could a team tell whether to spend the next 30 attempts checking the first decision?

[Working paper 1.1](manuscript/paper.pdf) · [DOI](https://doi.org/10.5281/zenodo.25708582) · [Study](https://sciencetostartup.com/research/recursive-self-improvement/) · [Try the scorecards](https://sciencetostartup.com/research/recursive-self-improvement/demo/) · [Dataset 1.1.0](https://huggingface.co/datasets/muse26/rsibench-first-attempt/tree/b281bd9bd1c6438199a8569d80795796575454a5) · [BibTeX](manuscript/citation.bib) · [Changes since 1.0](CHANGELOG.md)

**[New analysis · Which four stopped edits should get another 120 attempts?](followup/decision/README.md)** · [Reproduce offline](followup/decision/check.py)

## How a proposal can clear the screen and still lose

[Follow-up analysis and checks](followup/README.md) · [Companion essay](https://musaeminozdem.com/writing/the-first-column)

[Tobias Oberrauch’s earlier pull request](https://github.com/AgentExams/RSIBench/pull/4) identified the mismatch in the written protocol. [Pull request 6](https://github.com/AgentExams/RSIBench/pull/6) addresses the feedback the controller generates. Neither change supplies the missing attempts.

OpenAI Codex agents prepared the follow-up for Musa Emin Ozdem. It has not had independent human review. The linked paper records the original contributions.

[Eight studies of agent evaluation](https://sciencetostartup.com/research/agent-evaluation/)

[SWE-CI](https://sciencetostartup.com/research/when-the-pass-count-holds/) · [SREGym](https://sciencetostartup.com/research/sre-incident-diagnosis/) · [RSIBench](https://sciencetostartup.com/research/recursive-self-improvement/) · [Ramsey checkpoints](https://sciencetostartup.com/research/scientific-discovery/) · [WebArena-Pro](https://sciencetostartup.com/research/computer-use/) · [DuplexWorld-Omni](https://sciencetostartup.com/research/multimodal-agents/) · [DivEMT and QE4PE](https://sciencetostartup.com/research/economically-valuable-knowledge-work/) · [MMLU-Pro debate](https://sciencetostartup.com/research/multi-agent-calibration/)

## Which decisions might change?

We study GPT-5.6-Sol with Pi on Terminal in [Zhang et al., §4.5, Eq. 6 and Table 13](https://arxiv.org/pdf/2612.41450v1). We fix the proposals and the same saved incumbent after round four. We assume all 15 training tasks returned a valid binary score on every scheduled attempt. The loss-only screen stops exactly when the proposal fails at least three tasks the incumbent passed on its first attempt. We change just the saved incumbent attempt used for that comparison.

Under those conditions, either alternative column could reopen **zero through nine** stopped proposals. Across both alternatives at most **17 of 18** comparisons can reopen. The constructed histories keep the other 17 completed decisions unchanged. Those proposals finished with 14 scores below 36/45 and three ties. Removing the veto alone cannot make any of them win.

A reopening only authorizes further testing. Finishing all nine would add 270 scheduled attempts. A win would require at least 37/45, gains on two or more tasks and at least two passes on every previously perfect task. The actual follow-up outcomes are unknown. A different search might also generate different edits.

## Reproduce the results

Use Python 3.9 or later. The main checks use the standard library and work offline. From the repository root run

```sh
python3 -B reproduce.py
python3 -B -m unittest -v
python3 -B independent.py
python3 -B robustness.py
python3 -B manuscript/plot.py --check
```

The first command rebuilds all five tables and the checksum file in a temporary directory and compares every byte. The tests include a forged result with a matching checksum, misplaced rows, missing inputs and CRLF damage. To deliberately replace the six known files run `python3 -B reproduce.py --write` and review the diff. The writer accepts an empty directory or exactly those six regular files. It refuses unexpected files, including hidden ones, before writing.

With curl and Poppler installed, `python3 -B source.py` checks pinned SHA-256 values for the source PDF, the authors’ [online results](https://rsigym.org/study-data.js), the [Pi controller](https://github.com/AgentExams/RSIBench/blob/f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/performance_gate.py#L415-L445), [task selection](https://github.com/AgentExams/RSIBench/blob/f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/round.py#L1367-L1389) and [replay code](https://github.com/AgentExams/RSIBench/blob/f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/pass1_resume.py#L78-L90). It reads JavaScript as data and compares all 30 scores, deltas, decisions and reasons across two presentations of the same run. Review any source change before changing a pin. The historical controller revision, replay record, task masks and ordered results remain unknown.

## What changes under other assumptions?

At a hypothetical 80% chance per future attempt, conditional on each proposal's first outcomes, the same average accuracy can imply very different expected numbers of full-test wins. The bounds below keep the complete panel, fixed history and loss-only screen.

| How the 30 remaining outcomes within each proposal relate | Expected wins out of nine |
| --- | ---: |
| Independent | 0.257 to 0.898 |
| Both repeats of each task agree, with independent tasks | 0.457 to 1.108 |
| Any dependence | 0 to 7.853 |

The [exact checks](robustness.py) verify the last two rows and a separate policy change. If a proposal also had to beat the incumbent’s first mean, the upper limit would fall to nine reopenings across both columns, or eight if all 17 completed proposals still had to continue. We have no evidence that this extra requirement governed the reported decisions. A different denominator, deferred task or inherited score can also change the analysis.

## How to read the five tables

All five CSV files use UTF-8, commas and LF line endings. Only the first table describes the reported rounds. The other 5,643 rows are calculations or constructions. The viewer calls every split `train` by convention.

| Table | Rows | One row represents |
| --- | ---: | --- |
| `rounds.csv` | 30 | One published round with reconstructed counts |
| `swaps.csv` | 18 | One early stop in either of two constructed histories |
| `coefficients.csv` | 4,979 | One incumbent profile and a possible placement of first passes |
| `sensitivity.csv` | 101 | One assumed future success rate for the nine stopped proposals |
| `prospective.csv` | 545 | One of 109 incumbent profiles at one of five assumed rates for a new proposal |

### The round record

`round` starts at one. `repeats` is one at an early stop and three at a completed evaluation. Assuming a common panel of 15 tasks with every scheduled attempt scored, divide `candidate_passes` by 15 times `repeats` and `incumbent_passes` by 45. These counts are inferred. The table does not report the task masks. For example, a score of 66.67% could be 10/15 or 8/12 if a separate denominator were allowed.

`reason` records the first applicable decision in order. Several conditions can fail together.

1. `stop` — At least three tasks passed on the incumbent’s first attempt and failed on the proposal’s first attempt.
2. `veto` — At least one formerly perfect task passed at most once in three tries.
3. `few` — Fewer than two tasks improved their pass counts.
4. `mean` — The total did not strictly increase on the common panel.
5. `accept` — The proposal cleared the screen and all three final conditions.

### Constructed histories and completions

For each stopped `round`, `example` identifies a stable or sensitive construction. `hits` counts the proposal’s first passes. `losses_1`, `losses_2` and `losses_3` count paired losses against each saved column. A one in `resume_2` or `resume_3` means that reading that column instead of the first would authorize continuation. The comparison changes only the column. It holds the incumbent and the proposed changes fixed.

In both the coefficients and prospective tables, the six `n` fields count tasks by incumbent successes and first result. For example, `n21` counts two passes in three tries with a first pass. The allowed pairs are 00, 10, 11, 20, 21 and 31. No profile receives a probability weight.

In the coefficients table, `x0` through `x3` count challenger first passes among tasks with zero through three incumbent successes. They sum to `hits`. `c0` through `c4` count ways to clear the final conditions with exactly zero through four misses in the 30 missing positions. More than four misses rule out a win even after 11 initial hits.

### Rates, units and rounding

`p_percent` is a whole percentage. Divide by 100 to get the assumed probability per attempt. The model assumes independent attempts with this common rate within a proposal. It does not estimate the rate from the published incumbent.

In `sensitivity.csv`, `lower` and `upper` bound the **expected number of wins out of nine** at the specified rate. `mean_only` counts expected wins when only the total must improve. The 30 missing positions vary within each proposal, with original first results fixed. Counts print to **12 decimal places**. Of the 303 entries, 69 positive values round to zero. At 24% the lower endpoint is about 3.41 × 10⁻¹³. For exact work, sum each integer coefficient times the probability of its binary sequence, using the method in the paper.

In `prospective.csv`, all 45 results for a new proposal vary. Each output is a **probability from zero to one**, printed to **12 significant digits**. `accept` includes screening. `no_screen` applies only the final conditions. `stop` is the probability of failing the screen. `forgone` is the probability of stopping despite a full-test win. `mean_only` requires just a higher total. `reject26` is the probability of rejecting 26 independent proposals with the same acceptance probability and fixed incumbent.

## Inspect the reasoning

Run `python3 -B decision.py` for two synthetic proposals. Each passes 11 of 15 first attempts. A has 4, 0 and 0 losses against the three columns. B has 4, 4 and 4. Both can pass the full rule. The loss counts show that A depends on column choice. Finishing A outside the search tests whether the screen cost a full-test win. Estimating the frequency of missed wins requires representative follow-up.

* [compatible.py](compatible.py) constructs a 30-round panel for each profile, with inheritance and decision checks. Call `witness((0,0,4,0,1,10))` for a complete synthetic example.
* [continuation.py](continuation.py) counts valid continuations with dynamic programming. [independent.py](independent.py) uses subsets of the 30 unobserved positions. The checks compare every coefficient, including zero counts.
* [rule.py](rule.py) counts prospective outcomes by successes, task gains, losses and veto status. [certificate.py](certificate.py) checks whether a partial binary panel could still pass if every missing attempt succeeded. It implements an alternative diagnostic, separate from the official screen.
* [Controller tests](controller/README.md) explain the separate offline fixtures and [upstream patch](https://github.com/AgentExams/RSIBench/pull/6). The patch changes the report and leaves the scoring rule intact.

## Replication invitation

If you can repeat the comparison on a second search, use the [public issue form](https://github.com/tirtilaklak/rsibench-first-attempt/issues/new?template=decision.yml) to share anonymized counts or report a failed check. The [example record](examples/decision-v1.json) and [field notes](examples/) show the relevant information. Include both score denominators, eligibility and validity, repeat order, three losses per stopped proposal, controller revision and any reuse, replay or deferral. Exclude private logs, protected outcomes and credentials.

## Provenance and use

Musa Emin Ozdem selected the topic and proposed checking the stopping logic and feedback before increasing the minimum evaluation budget. He evaluated both scorecards and distinguished a targeted check from representative follow-up. ChatGPT and Claude reviewed the initial plan. OpenAI Codex and parallel agents performed source extraction, derivations, programming, fixture tests and drafting. No human replication or external peer review is claimed. This is an independent secondary analysis. No endorsement by the benchmark authors is implied.

Original code is available under the [MIT license](LICENSE). Original explanatory text and derived tables use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the upstream authors for the source data and software. Their terms remain in force.

## Source check · 30 December 2026

Nine proposals stopped after one repeat, leaving 270 attempts under a 15-task schedule. Among 17 completed proposals after round four, 14 fell short of 36 passes and three tied.

[Original source](https://arxiv.org/pdf/2612.41450v1#page=27) · [Check the calculation](https://sciencetostartup.com/research/tools/evidence/#rsibench-first-attempt) · [Study plan](https://sciencetostartup.com/research/tools/participate/protocol/)
