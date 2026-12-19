"""Tests verifying that profile.example.yml loads and validates cleanly."""

from pathlib import Path

from profile_readme_builder import ThemeName, load_profile

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_CONFIG_PATH = REPO_ROOT / "profile.example.yml"


def test_example_profile_loads_and_validates() -> None:
    """The repository's profile.example.yml must load without validation errors."""
    assert EXAMPLE_CONFIG_PATH.is_file()
    profile = load_profile(EXAMPLE_CONFIG_PATH)

    assert profile.basic.name == "Example Developer"
    assert profile.basic.github_username == "example-developer"
    assert profile.display.theme is ThemeName.DARK_PROFESSIONAL
    assert profile.skills.has_any() is True
    assert len(profile.projects) == 2
    assert len(profile.experience) == 2
    assert len(profile.education) == 1
    assert profile.get_custom_section("community") is not None
    assert "community" in profile.visible_sections()
