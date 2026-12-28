# What the First Attempt Decides in RSIBench

**Musa Emin Ozdem** · [ScienceToStartup](https://sciencetostartup.com/research/recursive-self-improvement/) · [ORCID](https://orcid.org/0009-0002-9130-9101)

Should a team pay to finish a proposed edit after its first test goes badly? In a 30-round study of recursive self-improvement, an automatic check stopped nine proposals after one attempt on each training task. These counts assume a valid binary result on every scheduled task. The incumbent had three recorded attempts per task. Only the first counted for this check.

The [published scores](https://arxiv.org/pdf/2612.41450v1#page=27) allow two very different histories. In one, reading the incumbent’s third attempt instead of its first would have reopened all nine evaluations. In the other, it would have reopened none. The incumbent can be identical in both. Neither history is an observation.

[Paper on Zenodo](https://doi.org/10.5281/zenodo.25705642) · [PDF](manuscript/paper.pdf) · [Hugging Face dataset](https://huggingface.co/datasets/muse26/rsibench-first-attempt) · [Try the two scorecards](https://sciencetostartup.com/research/recursive-self-improvement/demo/) · [BibTeX](manuscript/citation.bib)

## Reproduce the results

Use Python 3.9 or later. The core checks need no third-party packages, model access, keys or benchmark checkout. At the repository root run

```sh
python3 -B reproduce.py
python3 -B -m unittest -v
python3 -B independent.py
```

The first command rebuilds every CSV in a temporary directory. It compares bytes and the expected file set, then fails on any mismatch. The tests include a changed result with a matching checksum list and a timing error that preserves aggregate scores. The last command calculates the endpoints by counting sets of missed attempts directly. To regenerate the distributed tables intentionally, use `python3 -B reproduce.py --write`. Review the diff.

With curl and Poppler installed, `python3 -B source.py` checks the source PDF, the authors’ [online results](https://rsigym.org/study-data.js) and the [Pi controller](https://github.com/AgentExams/RSIBench/blob/f4801adeb15c1274b773211faae27c38a45e24ce/rsibench/pi_source/performance_gate.py#L415-L445) against pinned hashes. The script reads the JavaScript as data. It compares both printed scores, the delta and reason in all 30 rows and checks the PDF decision. These are two presentations of the same run. A source update requires inspection before a pin changes.

## What is being held fixed?

We study GPT-5.6-Sol with Pi on Terminal, [Zhang et al., §4.5, Eq. 6 and Table 13](https://arxiv.org/pdf/2612.41450v1). We assume the same 15 equally weighted tasks, complete binary results for every reported repeat, the first-repeat loss screen, and a common 36/45 incumbent after round four. Training can use valid subsets. If tasks were deferred, scores carried over, or another rule ran, revisit these assumptions before applying the bounds.

Nine proposals received 15 attempts each. Seventeen received 45 each. Three tied 36 and fourteen scored lower. Removing the severe-regression veto alone changes zero of the seventeen decisions. Finishing all nine others costs 270 extra attempts. We hold the original proposals fixed even if a different decision would have changed the later search. We do not count historical missed wins or estimate editor progress.

### Read the data

| File | Unit and interpretation |
| --- | --- |
| [Rounds](data/rounds.csv) | One record per published round. Integer passes reconstructed from the printed percentages. Candidate denominator is 15 times repeats. Incumbent denominator is 45. The reason is the first logged failure or acceptance. |
| [Column changes](data/swaps.csv) | Two synthetic nine-row histories. Losses count incumbent passes paired with a failed first candidate attempt. A resume flag of 1 means fewer than three losses. |
| [Coefficients](data/coefficients.csv) | One compatible incumbent histogram and candidate first-hit allocation per row. Field nbf counts tasks with b incumbent successes and first bit f. Field xb counts candidate first successes among tasks with b incumbent successes. Field cd counts accepted binary completions with d future misses. |
| [Continuation](data/sensitivity.csv) | One assumed pass probability per row, expressed in percent. Bounds on the expected number of the nine fixed proposals passing all final checks. The final column applies the mean alone. |
| [New proposals](data/prospective.csv) | One profile and assumed rate per row. Probabilities are fractions. Accept includes screening. No_screen keeps only the final checks. Stop counts screen failures. Forgone counts screen failures that would pass the full test. Mean_only uses just the total. Reject26 assumes independent identical proposals against one fixed incumbent. |

The continuation calculation fixes the observed first totals and assumes that every remaining attempt independently passes with the same probability. The prospective calculation applies this assumption to all 45 candidate attempts. All calculated numbers are model quantities or logical possibilities. The published training score is not a measurement of the probability of the missing attempts. The 109 profiles are possibilities, not a random sample or a uniform prior.

### Inspect the reasoning

Run `python3 -B decision.py` for two synthetic proposals. Each passes 11 of 15 first attempts. A has 4, 0 and 0 losses against the three columns. B has 4, 4 and 4. Both can pass the full rule. The loss counts show that A depends on column choice. Finishing A outside the search tests whether the screen cost a full-test win. Estimating the frequency of missed wins requires representative follow-up.

* [compatible.py](compatible.py) constructs a 30-round panel for each profile, with inheritance and decision checks. Call `witness((0,0,4,0,1,10))` for a complete synthetic example.
* [continuation.py](continuation.py) counts valid continuations with dynamic programming. [independent.py](independent.py) uses subsets of the 30 unobserved positions. The checks compare every coefficient, including zero counts.
* [rule.py](rule.py) counts prospective outcomes by successes, task gains, losses and veto status. [certificate.py](certificate.py) checks whether a partial binary panel could still pass if every missing attempt succeeded. It implements an alternative diagnostic, separate from the official screen.
* [Controller tests](controller/README.md) explain the separate offline fixtures and [upstream patch](https://github.com/AgentExams/RSIBench/pull/6). The patch changes the report and leaves the scoring rule intact.

## Replication invitation

Can you test the comparison on a second search? Open a [repository issue](https://github.com/tirtilaklak/rsibench-first-attempt/issues) with the controller revision, valid task count, three loss counts for each stopped row, and whether a fresh incumbent score was used. Redacted counts suffice. Keep private logs, protected outcomes and credentials out of the issue.

## Provenance and use

Musa Emin Ozdem selected the topic and proposed checking the stopping logic and feedback before increasing the minimum evaluation budget. ChatGPT and Claude reviewed the initial plan. OpenAI Codex and parallel agents performed source extraction, derivations, programming, fixture tests and drafting. No human replication or external peer review is claimed. This is an independent secondary analysis. No endorsement by the benchmark authors is implied.

Original code is available under the [MIT license](LICENSE). Original explanatory text and derived tables use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the upstream authors for the source data and software. Their terms remain in force.
