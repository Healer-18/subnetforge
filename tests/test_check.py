"""Tests for `forge check` — the static incentive self-check."""

from pathlib import Path

from subnetforge import checker, wizard


def _scaffold(tmp_path: Path, template: str = "llm-scoring") -> Path:
    outdir = tmp_path / f"proj-{template}"
    wizard.run_wizard(
        name=f"proj-{template}",
        template=template,
        path=outdir,
        netuid=None,
        description="test project",
        non_interactive=True,
    )
    return outdir


def test_generated_project_passes_check(tmp_path: Path):
    """A fresh `forge init` must pass `forge check` — generated code is clean.

    Every rule must PASS (not merely 'no FAIL'): the templates are written
    so a fresh scaffold is green out of the box.
    """
    for tid in ("llm-scoring", "data-validation", "prediction-market",
                "storage-compute", "image-scoring", "signal-scoring"):
        report = checker.run_checks(_scaffold(tmp_path, tid))
        assert report.passed, (tid, [(f.rule, f.severity) for f in report.findings])
        assert all(f.severity == "PASS" for f in report.findings), (
            tid, [(f.rule, f.severity) for f in report.findings]
        )


def test_missing_reward_is_fail(tmp_path: Path):
    empty = tmp_path / "empty"
    empty.mkdir()
    (empty / "miner.py").write_text("print('hi')\n", encoding="utf-8")
    report = checker.run_checks(empty)
    assert not report.passed
    assert any(f.rule == "R0 reward-present" and f.severity == "FAIL" for f in report.findings)


def test_unbounded_reward_warns(tmp_path: Path):
    proj = tmp_path / "risky"
    proj.mkdir()
    (proj / "reward.py").write_text(
        "def reward(response, reference=None, *, history=None):\n"
        "    return float(reference.get('quality', 0)) * 1000\n",
        encoding="utf-8",
    )
    report = checker.run_checks(proj)
    by_rule = {f.rule: f.severity for f in report.findings}
    assert by_rule["R1 reward-bounded"] == "WARN"
    assert by_rule["R2 anti-duplication"] == "WARN"
