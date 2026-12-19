"""Tests for the Jinja2 README rendering engine and all five themes."""

from pathlib import Path

import pytest

from profile_readme_builder import ThemeName, load_profile
from profile_readme_builder.models import (
    BasicInfo,
    CustomSection,
    DisplaySettings,
    ProfileConfig,
    ProjectItem,
)
from profile_readme_builder.rendering import generate_profile, render_readme

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("theme", list(ThemeName))
def test_all_five_themes_render_distinct_markdown(theme: ThemeName) -> None:
    """Each of the 5 themes renders valid, distinguishable Markdown."""
    profile = load_profile(REPO_ROOT / "profile.example.yml")
    output = render_readme(profile, theme_override=theme)

    assert f"<!-- Theme: {theme.value} -->" in output
    assert "Example Developer" in output
    assert "Example CLI Toolkit" in output
    assert "Community & Talks (Example)" in output


def test_section_visibility_and_ordering() -> None:
    """Hidden sections are omitted and visible sections follow section_ordering."""
    profile = ProfileConfig(
        basic=BasicInfo(name="Example User", github_username="example-user"),
        projects=[ProjectItem(name="Proj A", description="Desc A", featured=True)],
        display=DisplaySettings(
            section_visibility={"education": False, "experience": False, "github_stats": False},
            section_ordering=["basic", "custom_one", "projects"],
            custom_sections=[
                CustomSection(id="custom_one", title="Custom One", content="Hello custom!")
            ],
        ),
    )
    output = render_readme(profile)
    assert "## Custom One" in output
    assert "## Projects" in output
    assert "★ Proj A" in output
    assert "## Education" not in output
    assert "## Experience" not in output
    assert output.index("## Custom One") < output.index("## Projects")


def test_empty_sections_are_omitted_cleanly() -> None:
    """Empty optional sections do not emit broken or empty headings."""
    profile = ProfileConfig(
        basic=BasicInfo(name="Minimal User", github_username="minimal-user"),
        display=DisplaySettings(theme=ThemeName.MINIMAL),
    )
    output = render_readme(profile)
    assert "# Minimal User" in output
    assert "## Skills & Technologies" not in output
    assert "## Projects" not in output
    assert "## Experience" not in output
    assert "## Education" not in output
    assert "## Connect" not in output


def test_sanitizes_script_tags_in_markdown() -> None:
    """Raw <script> tags in user-controlled text are stripped."""
    profile = ProfileConfig(
        basic=BasicInfo(
            name="Safe User",
            github_username="safe-user",
            bio='Hello <script>alert("xss")</script> world',
        )
    )
    output = render_readme(profile)
    assert "<script>" not in output
    assert "Hello" in output


def test_generate_profile_writes_readme_and_relative_svg_assets(tmp_path: Path) -> None:
    """generate_profile writes README.md and assets/*.svg with relative paths."""
    profile = load_profile(REPO_ROOT / "profile.example.yml")
    result = generate_profile(profile, tmp_path)

    assert result.readme_path == tmp_path / "README.md"
    assert result.readme_path.is_file()
    assert (tmp_path / "assets" / "profile-banner.svg").is_file()
    assert (tmp_path / "assets" / "github-stats.svg").is_file()
    assert "assets/profile-banner.svg" in result.readme_content
    assert "assets/github-stats.svg" in result.readme_content
