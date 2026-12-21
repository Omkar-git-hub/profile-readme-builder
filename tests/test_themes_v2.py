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
    assert "assets/" in rendered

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

    client = TestClient(create_app(workspace_dir=tmp_path))
    prof_payload = client.get("/api/profile").json()["profile"]
    api_res = client.post("/api/theme", json={"profile": prof_payload, "theme": theme.value})
    assert api_res.status_code == 200
    assert f"<!-- Theme: {theme.value} -->" in api_res.json()["markdown"]
    assert api_res.json()["assets_svg"]


@pytest.mark.parametrize(
    ("theme", "marker"),
    [
        (ThemeName.AURA, "assets/aura-hero.svg"),
        (ThemeName.MAGAZINE, "assets/mag-cover.svg"),
        (ThemeName.GLASS_NEOFETCH, "assets/glass-neofetch.svg"),
        (ThemeName.NEON_CIRCUIT, "assets/neon-hero.svg"),
        (ThemeName.CASE_STUDY, "assets/case-hero.svg"),
    ],
)
def test_v2_themes(theme: ThemeName, marker: str, tmp_path: Path) -> None:
    """Each ProfileForge 2.0 theme renders cleanly across engine, CLI, and Studio."""
    assert len(list(ThemeName)) == 5
    assert_v2_theme(theme, tmp_path, marker)


def test_v2_themes_no_pro_gitskins_endpoints_and_no_hardcoded_author() -> None:
    """No Pro-gated GitSkins endpoints or hardcoded author data appear in any theme."""
    import re

    import httpx

    profile = load_profile(EXAMPLE_CONFIG)
    pro_paths = (
        "section/hero",
        "section/wordmark",
        "section/highlights",
        "section/stack",
        "section/projects",
        "section/chess",
        "section/social",
        "section/mag-",
        "section/glass-neofetch",
        "readme-reference/hero",
        "section/case-",
    )
    external_urls: set[str] = set()
    for theme in V2_THEMES:
        out = render_readme(profile, theme_override=theme)
        for pro_path in pro_paths:
            assert pro_path not in out, f"{pro_path} found in {theme.value}"
        assert "be-keb" not in out
        assert "BekeB" not in out
        assert "beakportfolio" not in out
        for url in re.findall(r'<img[^>]+src="(https://[^"]+)"', out):
            external_urls.add(url.replace("&amp;", "&"))

    assert any("readme-typing-svg.demolab.com" in u for u in external_urls)
    assert any("skillicons.dev/icons" in u for u in external_urls)
    assert any("gitskins.com/api/section/stats" in u for u in external_urls)

    # Verify actual external image URLs return valid SVGs without Pro preview watermarks
    try:
        with httpx.Client(timeout=15.0, follow_redirects=True) as client:
            for url in sorted(external_urls):
                resp = client.get(url)
                assert resp.status_code == 200, f"{url} returned {resp.status_code}"
                body_lower = resp.text.lower()
                assert "pro preview" not in body_lower, f"Pro watermark in {url}"
                assert "unlock this template" not in body_lower, f"Unlock prompt in {url}"
    except httpx.HTTPError as exc:
        pytest.skip(f"External image check skipped due to network error: {exc}")


def test_v2_native_svgs_are_valid_xml_and_animated() -> None:
    """All generated SVGs across the 5 themes are valid XML with expected animations."""
    import xml.etree.ElementTree as ET

    from profile_readme_builder.assets import generate_theme_svgs

    base = load_profile(EXAMPLE_CONFIG)
    for theme in V2_THEMES:
        prof = base.model_copy(deep=True)
        prof.display.theme = theme
        svgs = generate_theme_svgs(prof)
        assert svgs
        for rel_path, content in svgs.items():
            root = ET.fromstring(content)  # noqa: S314 - parsing locally generated SVG
            assert root.tag.endswith("svg"), f"{rel_path} is not valid SVG"
            assert "pro preview" not in content.lower()
        combined = "\n".join(svgs.values())
        if theme in (ThemeName.AURA, ThemeName.GLASS_NEOFETCH, ThemeName.NEON_CIRCUIT):
            assert "<animate" in combined or "<animateTransform" in combined


def test_user_profile_yml_renders_omkar_across_all_five_themes() -> None:
    """profile.yml renders Omkar-git-hub and resolved avatar across all five themes."""
    profile_path = REPO_ROOT / "profile.yml"
    if not profile_path.is_file():
        pytest.skip("profile.yml not present")
    profile = load_profile(profile_path)
    assert profile.basic.github_username == "Omkar-git-hub"
    assert profile.basic.avatar_url and "avatars.githubusercontent.com" in profile.basic.avatar_url

    for theme in V2_THEMES:
        out = render_readme(profile, theme_override=theme)
        assert f"<!-- Theme: {theme.value} -->" in out
        assert "Omkar Nikam" in out
        assert "Omkar-git-hub" in out
        assert "be-keb" not in out
        assert "BekeB" not in out
        assert "pv=" not in out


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


def test_v2_themes_handle_long_text_many_projects_and_valid_svg_xml() -> None:
    """All 5 themes handle long names/titles, >4 projects, and produce valid XML SVGs."""
    import xml.etree.ElementTree as ET

    from profile_readme_builder.assets import generate_theme_svgs
    from profile_readme_builder.models import ProjectItem

    long_projects = [
        ProjectItem(
            name=f"Project-{idx}-" + ("X" * 20),
            description="Long description " + ("word " * 25),
            repository_url=f"https://github.com/long-user/project-{idx}",
            technology_tags=["Python", "FastAPI", "TypeScript"],
            featured=(idx < 2),
        )
        for idx in range(6)
    ]
    profile = ProfileConfig(
        basic=BasicInfo(
            name="Alexandra Catherine Montgomery-Wellington",
            github_username="alex-montgomery",
            professional_title="Principal Distributed Systems & Platform Architect",
            location="San Francisco, California, United States",
        ),
        projects=long_projects,
    )
    for theme in V2_THEMES:
        themed = profile.model_copy(
            update={"display": profile.display.model_copy(update={"theme": theme})}
        )
        svgs = generate_theme_svgs(themed)
        assert len(svgs) >= 3
        for path, svg_text in svgs.items():
            root = ET.fromstring(svg_text)  # noqa: S314
            assert root.tag.endswith("svg"), f"{path} is not valid SVG"
        md = render_readme(themed)
        assert f"<!-- Theme: {theme.value} -->" in md
