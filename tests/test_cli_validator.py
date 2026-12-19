"""Tests for the python -m profile_readme_builder validation entrypoint."""

from pathlib import Path

from profile_readme_builder.__main__ import main


def test_main_validates_example_config(capsys: object) -> None:
    """main returns 0 for profile.example.yml."""
    repo_root = Path(__file__).resolve().parent.parent
    exit_code = main([str(repo_root / "profile.example.yml")])
    assert exit_code == 0


def test_main_returns_nonzero_for_invalid_usage_or_missing_file(tmp_path: Path) -> None:
    """main returns 2 for wrong arg count and 1 for missing/invalid files."""
    assert main([]) == 2
    assert main([str(tmp_path / "missing.yml")]) == 1
