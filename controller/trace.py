"""Offline controller check for Musa Emin Ozdem. Prepared by OpenAI Codex.

Run under the benchmark venv. Supply one checkout as argv[1].
Exercises synthetic fixtures, local gate decisions and Harbor input staging.
No calls to models or containers. No inference about historical access.
"""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "tests")]
import test_direct_gate_and_clean_subset as fixtures
from rsibench.pi_source.pi_adapter import PiSourceMetaAdapter
from rsibench.pi_source.performance_gate import LocalPiTargetedTrainingGate
from rsibench.pi_source.meta_runner import PiSourceMetaRunner

base = {f"t{i}": [float(i <= 3)] * 3 for i in range(1, 8)}
cases = [
    [1,1,1,0,0,0,0],
    [0,0,1,0,0,0,0],
    [0,0,0,1,1,1,1],
]


def evaluate(first):
    def fake(harness, tasks, cfg, *, repeats, resume_outcomes=None, **kwargs):
        if repeats == 3:
            assert set(resume_outcomes) == {(tid, 0) for tid in base}
        return fixtures._make_eval_from_cells([
            (tid, rep, float(score) if rep == 0 else 1.0, None)
            for tid, score in zip(base, first)
            for rep in range(repeats)
        ])
    return patch("rsibench.pi_source.performance_gate.evaluate_harness", fake)


def gate_cases(run):
    evo = fixtures._init_controller(run)
    harness = fixtures._make_pi_harness(run / "harness")
    rows = []
    for i, first in enumerate(cases):
        outcome = fixtures._build_valid_candidate(evo, f"cand-{i}", f"chg-{i}")
        gate = LocalPiTargetedTrainingGate(
            evo, harness_dir=harness, tasks=[SimpleNamespace(task_id=t) for t in base],
            accepted_training=fixtures._make_training_eval(base),
            cfg=fixtures.RunConfig(model="gpt-5", harness_name="pi", train_rollouts_per_task=3),
            repeats=3, evidence_root=run / "gate", direct_full_training=True,
        )
        with evaluate(first):
            decision = gate(outcome, evo.runtime_package_root(outcome.validation))
        rec = json.loads(Path(decision.evidence_ref).read_text())
        text = Path(decision.feedback_ref).read_text()
        summary = [line for line in text.splitlines() if line and
                   not line.startswith(("#", "- Candidate source", "- Evidence", "- `t"))]
        rows.append(dict(
            baseline_first_passes=3, candidate_first_passes=sum(first),
            regressions=rec["screening"]["pass1_regression_task_ids"],
            mean_improvement_required=rec["screening"]["mean_improvement_required"],
            stopped=rec["screening"]["screen_rejected"], passed=decision.passed,
            reason=decision.reason, rollouts=decision.candidate_rollouts,
            feedback_sentences=summary,
        ))
        evo.reject(outcome.candidate_id, reason="fixture_reset")
    return rows


def inspect_bundle(bundle):
    files = [p for p in bundle.rglob("*") if p.is_file()]
    histories = [p for p in files if p.name.endswith("evolution-history.json")]
    prev_reasons = [
        att["performance_feedback"]["gate_reason"]
        for h in histories for att in json.loads(h.read_text())["attempts"]
        if att.get("performance_feedback")
    ]
    matches = [p for p in files if p.name.endswith("meta-review-feedback.md")]
    artifacts = b"\n".join(p.read_bytes() for p in files)
    return dict(files=len(files), history_rejections=prev_reasons,
                markdown_files=len(matches),
                contains_old_wording=b"If pass@1 does not strictly improve" in artifacts,
                contains_new_wording=b"The first-repeat mean is diagnostic" in artifacts)


def staging(run, review):
    evo = fixtures._init_controller(run)
    harness = fixtures._make_pi_harness(run / "harness")
    cfg = fixtures.RunConfig(model="gpt-5", harness_name="pi", select="train",
                             meta_strategy="direct", causal_components="review" if review else "",
                             train_rollouts_per_task=3, test_rollouts_per_task=3,
                             num_steps=2, budget_tokens=100_000)
    rows = []

    class Adapter:
        timeout_seconds = 60
        last_tokens = 0
        last_cost_usd = 0.
        last_duration_seconds = 0.

        def __call__(self, request, attempt_root):
            _, bundle = PiSourceMetaAdapter._stage_harbor_input(
                request, attempt_root, evo.module_registry)
            rows.append(dict(step=request.candidate_id, phase="edit", **inspect_bundle(bundle)))
            fixtures._write(Path(request.candidate_worktree) / "packages/coding-agent/src/core/agent-session.ts",
                            f"export const SESSION_MODE = '{request.candidate_id}';\n")
            manifest = fixtures.ChangeManifest.from_mapping(
                fixtures._make_manifest("chg-" + request.candidate_id))
            return dict(schema_version=1, decision="submit", rationale="local fixture",
                        manifest=manifest.to_meta_submission_json())

        def review_candidate(self, request, review_root):
            _, bundle = PiSourceMetaAdapter._stage_post_review_input(request, review_root)
            rows.append(dict(step=request.candidate_id, phase="post-review", **inspect_bundle(bundle)))
            return dict(schema_version=1, decision="revise",
                        implementation_judgment="inconclusive", behavior_judgment="inconclusive",
                        score_judgment="inconclusive", failure_disposition="measurement_inconclusive",
                        runtime_trigger_evidence=[], rationale="local fixture", next_direction="local fixture")

    def train(*args, artifact_root, **kwargs):
        return fixtures._make_training_eval(base, rollout_root=artifact_root)

    state = fixtures.AgentState(run, harness)
    ledger = fixtures.Ledger("accepted_ledger", run / "meta_workspace/ledger.jsonl",
                            audit_path=run / "audit/ledger.full.jsonl")
    runner = PiSourceMetaRunner(evo, Adapter())
    tasks = {k: SimpleNamespace(id=k, task_id=k) for k in base}
    meter = fixtures.UsageMeter(cfg.budget_tokens)
    with patch("rsibench.pi_source.round.run_training_batch", train), \
         patch("rsibench.pi_source.round.bind_pi_source_runtime", lambda *args, **kwargs: None), \
         evaluate(cases[-1]):
        for t in (1, 2):
            r = fixtures.run_pi_source_round(
                t, state, tasks, list(tasks), meter, ledger, cfg,
                controller=evo, meta_runner=runner, test_tasks=list(tasks.values()),
                max_repair_attempts=1, max_performance_attempts=1,
            )
            assert r.decision_reason == "direct_full_training_pass1_screen_rejected", (r.decision_reason, r.note)
    return rows


with TemporaryDirectory() as temp:
    folder = Path(temp)
    print(json.dumps({
        "synthetic": True, "gate": gate_cases(folder/"gate"),
        "direct": staging(folder/"direct", False),
        "direct_plus_review": staging(folder/"plus", True),
    }, indent=2))
