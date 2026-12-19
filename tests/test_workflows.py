"""Tests validating GitHub Actions workflow YAML files."""

from pathlib import Path

import yaml

WORKFLOWS_DIR = Path(__file__).resolve().parent.parent / ".github" / "workflows"


def test_workflow_files_are_valid_yaml_with_permissions() -> None:
    """All workflow YAML files parse cleanly and declare explicit permissions."""
    expected = {"ci.yml", "generate-manual.yml", "generate-scheduled.yml"}
    actual = {p.name for p in WORKFLOWS_DIR.glob("*.yml")}
    assert expected.issubset(actual)

    for name in expected:
        data = yaml.safe_load((WORKFLOWS_DIR / name).read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        assert "permissions" in data
        assert "jobs" in data
