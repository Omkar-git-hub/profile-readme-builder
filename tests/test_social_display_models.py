"""Tests for SocialLinks, CustomSection, GitHubStatsSettings, and DisplaySettings."""

import pytest
from pydantic import ValidationError

from profile_readme_builder.models import (
    CustomLink,
    CustomSection,
    DisplaySettings,
    GitHubStatsSettings,
    SocialLinks,
    ThemeName,
)


def test_social_links_valid_and_custom() -> None:
    """SocialLinks validates standard and custom HTTP(S) URLs."""
    social = SocialLinks(
        github="https://github.com/example-user",
        linkedin="https://linkedin.com/in/example-user",
        portfolio="https://example.dev",
        personal_website="https://blog.example.dev",
        custom_links=[CustomLink(label="Mastodon", url="https://mastodon.social/@example")],
    )
    assert social.custom_links[0].label == "Mastodon"

    with pytest.raises(ValidationError):
        SocialLinks(github="javascript:alert(1)")


def test_display_settings_theme_normalization_and_defaults() -> None:
    """DisplaySettings normalizes human-friendly theme names and rejects unknown themes."""
    settings = DisplaySettings(theme="Light Professional")  # type: ignore[arg-type]
    assert settings.theme is ThemeName.LIGHT_PROFESSIONAL
    assert settings.github_stats == GitHubStatsSettings()
    assert settings.is_section_visible("about") is True

    with pytest.raises(ValidationError):
        DisplaySettings(theme="unknown-theme")  # type: ignore[arg-type]


def test_custom_sections_ordering_and_visibility() -> None:
    """Custom sections integrate with section_ordering and section_visibility."""
    settings = DisplaySettings(
        theme=ThemeName.TERMINAL,
        section_visibility={"about": False, "speaking": True},
        section_ordering=["basic", "speaking", "projects", "social"],
        custom_sections=[
            CustomSection(
                id="speaking",
                title="Speaking",
                content="Talks on Python packaging.",
            ),
            CustomSection(
                id="writing",
                title="Writing",
                content="Technical articles.",
                enabled=True,
                order=1,
            ),
        ],
    )
    assert settings.resolved_section_order() == [
        "basic",
        "speaking",
        "projects",
        "social",
        "writing",
    ]


def test_display_settings_rejects_invalid_or_duplicate_sections() -> None:
    """Duplicate custom IDs, built-in collisions, and unknown ordering keys fail."""
    with pytest.raises(ValidationError, match="collides with a built-in section"):
        CustomSection(id="projects", title="Dup", content="Content")

    with pytest.raises(ValidationError, match="Duplicate custom section id"):
        DisplaySettings(
            custom_sections=[
                CustomSection(id="talks", title="Talks 1", content="A"),
                CustomSection(id="talks", title="Talks 2", content="B"),
            ]
        )

    with pytest.raises(ValidationError, match="Unknown section 'nonexistent'"):
        DisplaySettings(section_ordering=["basic", "nonexistent"])

    with pytest.raises(ValidationError, match="Duplicate section 'basic'"):
        DisplaySettings(section_ordering=["basic", "basic"])

    with pytest.raises(ValidationError, match="Unknown section 'ghost'"):
        DisplaySettings(section_visibility={"ghost": True})
