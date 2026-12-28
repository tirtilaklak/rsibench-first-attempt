# Does the explanation match the decision?

The controller at [f4801ad](https://github.com/AgentExams/RSIBench/tree/f4801adeb15c1274b773211faae27c38a45e24ce) compares first attempts by task. Its Markdown feedback also describes a mean requirement. A small offline test separates the two. Use a fresh Python 3.13 environment with Git. Review the upstream source before installing it. The optional test executes benchmark code locally and supplies synthetic replies.

```sh
git clone https://github.com/AgentExams/RSIBench.git /tmp/rsibench-source
git -C /tmp/rsibench-source checkout --detach f4801adeb15c1274b773211faae27c38a45e24ce
python3.13 -m venv .venv
.venv/bin/python -m pip install -e '/tmp/rsibench-source[dev]'
.venv/bin/python controller/trace.py /tmp/rsibench-source > before.json
git -C /tmp/rsibench-source fetch origin refs/pull/6/head
git -C /tmp/rsibench-source checkout --detach 5d79d45de6bddd2af6aed9a32cdf8a159fe81b5c
.venv/bin/python controller/trace.py /tmp/rsibench-source > after.json
```

On seven tasks the baseline passes the first three every time. Three first-round challenger strings are 1110000, 0010000 and 0001111. Further attempts always pass when requested. The first two run 21 cells. The last runs seven. The patch corrects the explanation and reports cells recorded. It leaves outcomes unchanged.

The second test stages two rejections with simulated training, edit and review responses. In these fixtures the second direct editor receives rejection history in JSON. The feedback Markdown appears in a separate post-review bundle when review is enabled. Staging does not show what a model read or what happened in the historical search. Local dependency versions and file counts may differ. No real agent or live container is required.
