"""Tests for the template registry and rendering."""

from pathlib import Path

from subnetforge import templates


def test_all_template_ids_registered():
    assert set(templates.TEMPLATE_IDS) == {
        "llm-scoring",
        "data-validation",
        "prediction-market",
        "storage-compute",
        "image-scoring",
        "signal-scoring",
    }


def test_templates_dir_exists():
    assert templates.templates_dir().is_dir()
    assert (templates.templates_dir() / "_shared").is_dir()


def test_each_mode_has_description_and_reward(tmp_path: Path):
    for tid in templates.TEMPLATE_IDS:
        mode_dir = templates.templates_dir() / tid
        assert (mode_dir / "description.md").is_file(), tid
        assert (mode_dir / "reward.py.jinja").is_file(), tid
