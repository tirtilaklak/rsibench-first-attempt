# Release history

## Software and data documentation 1.1.0 · Working paper 1.1 · 28 December 2026

The [paper](https://doi.org/10.5281/zenodo.25708582) clarifies the common 15-task panel, valid binary scores for all scheduled attempts, the loss-only decision and fixed proposals against one incumbent after round four. The main bound is unchanged under these assumptions. The revised paper distinguishes the inspected implementation from the unknown historical revision.

- Section 7 tests dependence among unobserved trials. Section 9 checks separate denominators and the effect of requiring a strictly higher first mean. [robustness.py](robustness.py) provides exact arithmetic and constructed histories. None of these tests ran a new model.
- Table 5 counts 109 incumbent profiles and reports losses within each profile in percentage points. The figure generator reads the marker values and annotation directly from the same table as the curves.
- The writer checks the directory before replacing the five CSVs and manifest. Git and Python both preserve LF endings. Tests cover all 3,600 two-task prefix cases, corrupted files, the synthetic decision record and the new calculations. The workflow runs on Windows and Linux.
- All five CSVs and their SHA256SUMS are identical to the original release. [Data revision b281bd9](https://huggingface.co/datasets/muse26/rsibench-first-attempt/tree/b281bd9bd1c6438199a8569d80795796575454a5) updates documentation, citation and Git line endings. The data dictionary notes 69 positive values displayed as zero.

## Software 1.0.0 · Working paper 1.0 · 28 December 2026

[Paper and archive](https://doi.org/10.5281/zenodo.25705642) · [GitHub release](https://github.com/tirtilaklak/rsibench-first-attempt/releases/tag/v1.0.0) · [Original tables](https://huggingface.co/datasets/muse26/rsibench-first-attempt/tree/28baaf08a1810e25a15c2bdef0016f558b849273)

The original archive used [5953f82](https://github.com/tirtilaklak/rsibench-first-attempt/tree/5953f8260ec0ddf2fe384f40cabe8625b0d24d69) for the calculations. The subsequent [tagged tree](https://github.com/tirtilaklak/rsibench-first-attempt/tree/a9a5f7786735ee051e219f51c434b2638e0e139d) added manuscript materials and citation information. Use an LF checkout for that historical version.
