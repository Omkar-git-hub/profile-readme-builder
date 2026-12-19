"""Tests for the profileforge Typer CLI commands."""

import zipfile
from pathlib import Path

from typer.testing import CliRunner

from profile_readme_builder.cli import app

runner = CliRunner()
REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_CONFIG = REPO_ROOT / "profile.example.yml"


def test_cli_init_and_overwrite_protection(tmp_path: Path) -> None:
    """init creates a config file and refuses to overwrite without --force."""
    target = tmp_path / "profile.yml"
    res1 = runner.invoke(app, ["init", "--output", str(target)])
    assert res1.exit_code == 0
    assert target.is_file()

    res2 = runner.invoke(app, ["init", "--output", str(target)])
    assert res2.exit_code == 1

    res3 = runner.invoke(app, ["init", "--output", str(target), "--force"])
    assert res3.exit_code == 0


def test_cli_validate_success_and_failure(tmp_path: Path) -> None:
    """validate returns 0 for valid config and 1 for missing/invalid config."""
    ok = runner.invoke(app, ["validate", "--config", str(EXAMPLE_CONFIG)])
    assert ok.exit_code == 0
    assert "Valid profile configuration" in ok.output

    missing = runner.invoke(app, ["validate", "--config", str(tmp_path / "nope.yml")])
    assert missing.exit_code == 1


def test_cli_generate_preview_and_export(tmp_path: Path) -> None:
    """generate, preview, and export commands produce expected outputs."""
    out_dir = tmp_path / "site"
    gen = runner.invoke(
        app,
        [
            "generate",
            "--config",
            str(EXAMPLE_CONFIG),
            "--output-dir",
            str(out_dir),
            "--theme",
            "neon-circuit",
        ],
    )
    assert gen.exit_code == 0
    assert (out_dir / "README.md").is_file()
    assert (out_dir / "assets" / "profile-banner.svg").is_file()

    prev = runner.invoke(
        app,
        ["preview", "--config", str(EXAMPLE_CONFIG), "--theme", "glass-neofetch"],
    )
    assert prev.exit_code == 0
    assert "<!-- Theme: glass-neofetch -->" in prev.output

    zip_path = tmp_path / "bundle.zip"
    exp = runner.invoke(
        app,
        ["export", "--config", str(EXAMPLE_CONFIG), "--output", str(zip_path)],
    )
    assert exp.exit_code == 0
    assert zip_path.is_file()
    with zipfile.ZipFile(zip_path, "r") as zf:
        assert "README.md" in zf.namelist()
        assert "assets/profile-banner.svg" in zf.namelist()
