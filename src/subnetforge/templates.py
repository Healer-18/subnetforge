"""Incentive-template registry and project rendering (`forge init` backend).

Templates live in the repo-root ``templates/`` directory (shared skeletons
plus one ``reward.py.jinja`` and ``description.md`` per incentive mode).
"""

from __future__ import annotations

import os
import shutil
import stat
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

TEMPLATES: dict[str, dict[str, str]] = {
    "llm-scoring": {
        "name": "LLM inference scoring",
        "summary": "Score LLM outputs for quality, penalise duplicates and templated replies.",
        "sample_response": "The capital of France is Paris.",
        "sample_reference": '{"quality": 0.9, "similarity": 0.05}',
    },
    "data-validation": {
        "name": "Data collection & validation",
        "summary": "Reward miners for valid, fresh, non-duplicated datasets.",
        "sample_response": "dataset-v1",
        "sample_reference": '{"valid": 95, "total": 100, "fresh": True, "duplicates": 2}',
    },
    "prediction-market": {
        "name": "Prediction market",
        "summary": "Brier-score forecasts against delayed ground truth.",
        "sample_response": "forecast",
        "sample_reference": '{"forecast": 0.8, "outcome": 1}',
    },
    "storage-compute": {
        "name": "Storage / compute proof",
        "summary": "Reward verified storage and compute availability.",
        "sample_response": "proof",
        "sample_reference": '{"verified": 98, "total": 100, "uptime": 0.99}',
    },
    "image-scoring": {
        "name": "Image generation scoring",
        "summary": "Score generated images for quality and penalise near-duplicates.",
        "sample_response": "image-001",
        "sample_reference": '{"quality": 0.85, "similarity": 0.1}',
    },
    "signal-scoring": {
        "name": "Trading signal scoring",
        "summary": "Risk-adjusted signal quality with staleness penalties.",
        "sample_response": "signal",
        "sample_reference": '{"returns": [0.01, 0.02, -0.005, 0.015], "stale": False}',
    },
}
TEMPLATE_IDS = list(TEMPLATES)

# Files every generated project gets (rendered from templates/_shared/).
SHARED_FILES = [
    ("miner.py.jinja", "miner.py"),
    ("validator.py.jinja", "validator.py"),
    ("README.md.jinja", "README.md"),
    ("test_reward.py.jinja", "tests/test_reward.py"),
    ("deploy.sh.jinja", "scripts/testnet-deploy.sh"),
    (".gitignore.jinja", ".gitignore"),
]


def templates_dir() -> Path:
    """Locate the repo-root templates/ directory."""
    override = os.environ.get("SUBNETFORGE_TEMPLATES")
    if override:
        return Path(override)
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        candidate = parent / "templates"
        if candidate.is_dir():
            return candidate
    return Path.cwd() / "templates"


def render_project(template_id: str, context: dict, outdir: Path) -> Path:
    """Render a full subnet project from a template into ``outdir``."""
    tdir = templates_dir()
    mode_dir = tdir / template_id
    shared_dir = tdir / "_shared"
    if not mode_dir.is_dir():
        raise FileNotFoundError(f"Template directory not found: {mode_dir}")
    if not shared_dir.is_dir():
        raise FileNotFoundError(f"Shared template directory not found: {shared_dir}")

    env = Environment(
        loader=FileSystemLoader([str(shared_dir), str(mode_dir)]),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    outdir.mkdir(parents=True, exist_ok=True)

    # Shared skeleton files.
    for src_name, rel in SHARED_FILES:
        rendered = env.get_template(src_name).render(**context)
        target = outdir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")

    # Mode-specific reward function.
    rendered = env.get_template("reward.py.jinja").render(**context)
    (outdir / "reward.py").write_text(rendered, encoding="utf-8")

    # Mode description (plain markdown, copied as-is).
    desc = mode_dir / "description.md"
    if desc.is_file():
        shutil.copyfile(desc, outdir / "INCENTIVE.md")

    # Make the deploy script executable.
    deploy = outdir / "scripts" / "testnet-deploy.sh"
    if deploy.is_file():
        deploy.chmod(deploy.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return outdir
