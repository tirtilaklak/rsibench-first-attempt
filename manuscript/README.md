# Working paper 1.1

[What the First Attempt Decides in RSIBench](paper.pdf) by Musa Emin Ozdem. [DOI](https://doi.org/10.5281/zenodo.25708582) · [Version history](../CHANGELOG.md) · [BibTeX](citation.bib)

From this directory run `python3 -B plot.py --check` to compare Figure 1 with the released table. Run `python3 -B plot.py` to regenerate the curves, markers and numeric label. With Tectonic and Poppler installed, `sh build.sh` compiles the manuscript and lists the first and last content lines of each page.

The two inputs for a fresh build are `paper.tex` and `curves.tex`. If using the standalone source ZIP, extract both in the same directory and run `tectonic paper.tex`. A clean rebuild may change metadata, timestamps or font versions. For the archived PDF compare against the SHA-256 below.

    a4056737b5d842c62d89a39619128fdc1a8a947688d2716e9d564bd7e258bfaa  paper.pdf
