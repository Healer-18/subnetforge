"""Tests for `forge init` project generation (all 6 templates)."""

import subprocess
import sys
from pathlib import Path

from subnetforge import templates, wizard


def _generated_files(outdir: Path) -> set[str]:
    return {str(p.relative_to(outdir)) for p in outdir.rglob("*") if p.is_file()}


def test_init_renders_all_templates(tmp_path: Path):
    for tid in templates.TEMPLATE_IDS:
        outdir = tmp_path / f"proj-{tid}"
        wizard.run_wizard(
            name=f"proj-{tid}",
            template=tid,
            path=outdir,
            netuid=None,
            description="test project",
            non_interactive=True,
        )
        files = _generated_files(outdir)
        for expected in (
            "miner.py",
            "validator.py",
            "reward.py",
            "README.md",
            "INCENTIVE.md",
            "tests/test_reward.py",
            "scripts/testnet-deploy.sh",
            ".gitignore",
        ):
            assert expected in files, (tid, expected)


def test_generated_project_tests_pass(tmp_path: Path):
    """Every generated project's own pytest suite must pass."""
    for tid in templates.TEMPLATE_IDS:
        outdir = tmp_path / f"proj-{tid}"
        wizard.run_wizard(
            name=f"proj-{tid}",
            template=tid,
            path=outdir,
            netuid=None,
            description="test project",
            non_interactive=True,
        )
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", str(outdir / "tests")],
            capture_output=True,
            text=True,
            cwd=outdir,
        )
        assert result.returncode == 0, (tid, result.stdout, result.stderr)


def test_init_rejects_unknown_template(tmp_path: Path):
    import pytest

    with pytest.raises(wizard.WizardError):
        wizard.run_wizard(
            name="bad",
            template="no-such-template",
            path=tmp_path / "bad",
            netuid=None,
            description="x",
            non_interactive=True,
        )


def test_init_refuses_nonempty_dir(tmp_path: Path):
    import pytest

    outdir = tmp_path / "busy"
    outdir.mkdir()
    (outdir / "keep.txt").write_text("keep", encoding="utf-8")
    with pytest.raises(wizard.WizardError):
        wizard.run_wizard(
            name="busy",
            template="llm-scoring",
            path=outdir,
            netuid=None,
            description="x",
            non_interactive=True,
        )
