"""Tests for Phase 6 Developer & Technical templates."""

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


@pytest.mark.parametrize(
    "theme",
    [
        ThemeName.MONOSPACE_CV,
        ThemeName.ENGINEER,
        ThemeName.FRONTEND_DEVELOPER,
        ThemeName.BACKEND_DEVELOPER,
        ThemeName.DEVOPS_ENGINEER,
        ThemeName.DATA_LAB,
        ThemeName.AI_ENGINEER,
        ThemeName.COMPETITIVE_PROGRAMMER,
        ThemeName.OPEN_SOURCE_MAINTAINER,
        ThemeName.OSS_BUILDER,
        ThemeName.OPEN_SOURCE_PROOF,
        ThemeName.PROJECT_SHOWCASE,
        ThemeName.PROJECT_MAP,
        ThemeName.BLUEPRINT_CAD,
        ThemeName.PLAIN_TERMINAL,
    ],
)
def test_phase6_templates(theme: ThemeName, tmp_path: Path) -> None:
    """Each Phase 6 template renders cleanly across engine, CLI, and Preview Studio."""
    profile = load_profile(EXAMPLE_CONFIG)
    rendered = render_readme(profile, theme_override=theme)
    assert f"<!-- Theme: {theme.value} -->" in rendered
    assert "Example Developer" in rendered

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

    client = TestClient(create_app(workspace_dir=tmp_path))
    prof_payload = client.get("/api/profile").json()["profile"]
    api_res = client.post("/api/theme", json={"profile": prof_payload, "theme": theme.value})
    assert api_res.status_code == 200
    assert f"<!-- Theme: {theme.value} -->" in api_res.json()["markdown"]
