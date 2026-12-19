"""Tests for ProfileForge 2.0 redesigned themes."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from profile_readme_builder import ThemeName, load_profile
from profile_readme_builder.api import create_app
from profile_readme_builder.cli import app as cli_app
from profile_readme_builder.models import BasicInfo, CustomSection, DisplaySettings, ProfileConfig
from profile_readme_builder.rendering import render_readme

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_CONFIG = REPO_ROOT / "profile.example.yml"
runner = CliRunner()


def assert_v2_theme(theme: ThemeName, tmp_path: Path, expected_marker: str) -> None:
    """Verify rendering, escaping, contribution section, CLI, and Studio for a 2.0 theme."""
    profile = load_profile(EXAMPLE_CONFIG)
    rendered = render_readme(profile, theme_override=theme)
    assert f"<!-- Theme: {theme.value} -->" in rendered
    assert expected_marker in rendered
    assert "Example Developer" in rendered
    assert "assets/profile-banner.svg" in rendered
    assert "assets/github-stats.svg" in rendered

    minimal = ProfileConfig(
        basic=BasicInfo(
            name="Safe <script>alert(1)</script> User",
            github_username="safe-user",
        ),
        display=DisplaySettings(
            theme=theme,
            section_visibility={"education": False},
            section_ordering=["basic", "note"],
            custom_sections=[CustomSection(id="note", title="Note", content="Custom body")],
        ),
    )
    minimal_out = render_readme(minimal)
    assert "<script>" not in minimal_out
    assert "Note" in minimal_out
    assert "Education" not in minimal_out

    out_dir = tmp_path / theme.value
    cli_res = runner.invoke(
        cli_app,
        [
            "generate",
            "--config",
            str(EXAMPLE_CONFIG),
            "--output-dir",
            str(out_dir),
            "--theme",
            theme.value,
        ],
    )
    assert cli_res.exit_code == 0
    assert (out_dir / "README.md").is_file()
    assert (out_dir / "assets" / "profile-banner.svg").is_file()
    assert (out_dir / "assets" / "github-stats.svg").is_file()

    client = TestClient(create_app(workspace_dir=tmp_path))
    prof_payload = client.get("/api/profile").json()["profile"]
    api_res = client.post("/api/theme", json={"profile": prof_payload, "theme": theme.value})
    assert api_res.status_code == 200
    assert f"<!-- Theme: {theme.value} -->" in api_res.json()["markdown"]


@pytest.mark.parametrize(
    ("theme", "marker"),
    [
        (ThemeName.AURA, "AN EDITORIAL PROFILE"),
        (ThemeName.MAGAZINE, "FEATURE ISSUE"),
        (ThemeName.GLASS_NEOFETCH, "@github"),
        (ThemeName.NEON_CIRCUIT, "whoami"),
        (ThemeName.CASE_STUDY, "Case Study"),
    ],
)
def test_v2_themes(theme: ThemeName, marker: str, tmp_path: Path) -> None:
    """Each ProfileForge 2.0 theme renders cleanly across engine, CLI, and Studio."""
    assert_v2_theme(theme, tmp_path, marker)
