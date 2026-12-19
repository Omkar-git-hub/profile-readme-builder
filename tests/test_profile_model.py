"""Tests for the root ProfileConfig model."""

import pytest
from pydantic import ValidationError

from profile_readme_builder.models import (
    BasicInfo,
    CustomSection,
    DisplaySettings,
    ProfileConfig,
    ProjectItem,
    ThemeName,
)


def test_profile_config_minimal_defaults() -> None:
    """ProfileConfig requires only basic info and populates sensible defaults."""
    profile = ProfileConfig(basic=BasicInfo(name="Example User", github_username="example-user"))
    assert profile.display.theme is ThemeName.DARK_PROFESSIONAL
    assert profile.about.heading == "About Me"
    assert profile.projects == []
    assert "basic" in profile.visible_sections()
    assert profile.get_custom_section("missing") is None


def test_profile_config_helpers() -> None:
    """ProfileConfig helpers return featured projects, custom sections, and visible order."""
    profile = ProfileConfig(
        basic=BasicInfo(name="Example User", github_username="example-user"),
        projects=[
            ProjectItem(name="Alpha", description="First", featured=True),
            ProjectItem(name="Beta", description="Second", featured=False),
        ],
        display=DisplaySettings(
            theme=ThemeName.NEON,
            section_visibility={"education": False},
            custom_sections=[
                CustomSection(id="certifications", title="Certifications", content="Example Cert")
            ],
        ),
    )
    assert [p.name for p in profile.featured_projects()] == ["Alpha"]
    assert profile.get_custom_section("certifications") is not None
    visible = profile.visible_sections()
    assert "education" not in visible
    assert "certifications" in visible


def test_profile_config_requires_basic() -> None:
    """Missing basic section raises ValidationError."""
    with pytest.raises(ValidationError):
        ProfileConfig()  # type: ignore[call-arg]
