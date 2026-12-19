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
        (ThemeName.MAGAZINE, "Things I built"),
        (ThemeName.GLASS_NEOFETCH, "@github"),
        (ThemeName.NEON_CIRCUIT, "whoami"),
        (ThemeName.CASE_STUDY, "Case Study"),
    ],
)
def test_v2_themes(theme: ThemeName, marker: str, tmp_path: Path) -> None:
    """Each ProfileForge 2.0 theme renders cleanly across engine, CLI, and Studio."""
    assert_v2_theme(theme, tmp_path, marker)


V2_THEMES = [
    ThemeName.AURA,
    ThemeName.MAGAZINE,
    ThemeName.GLASS_NEOFETCH,
    ThemeName.NEON_CIRCUIT,
    ThemeName.CASE_STUDY,
]


def test_v2_themes_reflect_yaml_changes_dynamically(tmp_path: Path) -> None:
    """Modifying profile.yml updates rendered Markdown and SVGs across all 5 v2 themes."""
    yml_path = tmp_path / "profile.yml"
    yml_path.write_text(
        """
basic:
  name: "SENTINEL_NAME_ALPHA"
  github_username: "sentinel-alpha"
  professional_title: "SENTINEL_TITLE_ALPHA"
  bio: "SENTINEL_BIO_ALPHA"
  location: "SENTINEL_LOC_ALPHA"
skills:
  programming_languages: ["SENTINEL_LANG_RUST"]
projects:
  - name: "SENTINEL_PROJ_OLD"
    description: "Old project description"
    technology_tags: ["Rust"]
    featured: true
experience:
  - role: "SENTINEL_ROLE_ALPHA"
    organization: "SENTINEL_ORG_ALPHA"
    start_date: "2024-01"
    current_position: true
education:
  - institution: "SENTINEL_UNI_ALPHA"
    degree: "B.S."
social:
  github: "https://github.com/sentinel-alpha"
display:
  theme: "aura"
  custom_sections:
    - id: "certifications"
      title: "Certifications"
      content: "SENTINEL_CERT_ALPHA"
""",
        encoding="utf-8",
    )

    profile_v1 = load_profile(yml_path)
    for theme in V2_THEMES:
        out_v1 = render_readme(profile_v1, theme_override=theme)
        for token in (
            "SENTINEL_NAME_ALPHA",
            "sentinel-alpha",
            "SENTINEL_TITLE_ALPHA",
            "SENTINEL_PROJ_OLD",
            "SENTINEL_LANG_RUST",
            "SENTINEL_ROLE_ALPHA",
            "SENTINEL_UNI_ALPHA",
            "SENTINEL_CERT_ALPHA",
        ):
            assert token in out_v1, f"{token} missing in {theme.value}"

    # Modify YAML: update name/title/location, swap project, update skills & social
    yml_path.write_text(
        """
basic:
  name: "SENTINEL_NAME_BETA"
  github_username: "sentinel-beta"
  professional_title: "SENTINEL_TITLE_BETA"
  location: "SENTINEL_LOC_BETA"
skills:
  programming_languages: ["SENTINEL_LANG_ZIG"]
projects:
  - name: "SENTINEL_PROJ_NEW"
    description: "New project description"
    technology_tags: ["Zig"]
    featured: true
social:
  portfolio: "https://sentinel-beta.example.dev"
display:
  theme: "case-study"
""",
        encoding="utf-8",
    )

    profile_v2 = load_profile(yml_path)
    for theme in V2_THEMES:
        out_v2 = render_readme(profile_v2, theme_override=theme)
        assert "SENTINEL_NAME_BETA" in out_v2
        assert "SENTINEL_TITLE_BETA" in out_v2
        assert "SENTINEL_PROJ_NEW" in out_v2
        assert "SENTINEL_LANG_ZIG" in out_v2
        assert "https://sentinel-beta.example.dev" in out_v2
        assert "SENTINEL_PROJ_OLD" not in out_v2
        assert "## Education" not in out_v2


def test_v2_themes_studio_save_reload_and_cli_consistency(tmp_path: Path) -> None:
    """Studio save/reload and CLI generate produce consistent output for v2 themes."""
    client = TestClient(create_app(workspace_dir=tmp_path))
    profile = client.get("/api/profile").json()["profile"]
    profile["basic"]["name"] = "STUDIO_SENTINEL_USER"
    profile["display"]["theme"] = "neon-circuit"

    save_res = client.post("/api/save", json={"profile": profile})
    assert save_res.status_code == 200

    reloaded = client.get("/api/profile").json()["profile"]
    assert reloaded["basic"]["name"] == "STUDIO_SENTINEL_USER"
    assert reloaded["display"]["theme"] == "neon-circuit"

    studio_prev = client.post(
        "/api/theme", json={"profile": reloaded, "theme": "neon-circuit"}
    ).json()["markdown"]

    out_dir = tmp_path / "cli_out"
    cli_res = runner.invoke(
        cli_app,
        ["generate", "--config", str(tmp_path / "profile.yml"), "--output-dir", str(out_dir)],
    )
    assert cli_res.exit_code == 0
    cli_md = (out_dir / "README.md").read_text(encoding="utf-8")
    assert studio_prev == cli_md
