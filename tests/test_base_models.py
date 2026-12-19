"""Tests for base models, enums, URL validation, and exceptions."""

import pytest
from pydantic import ValidationError

from profile_readme_builder.exceptions import (
    FieldValidationDetail,
    ProfileLoadError,
    ProfileValidationError,
)
from profile_readme_builder.models.base import (
    BuiltInSection,
    GitHubUsername,
    NonEmptyStr,
    OptionalSafeHttpUrl,
    ProfileBaseModel,
    SafeHttpUrl,
    ThemeName,
    clean_string_list,
    normalize_theme_value,
)


class _SampleModel(ProfileBaseModel):
    name: NonEmptyStr
    username: GitHubUsername
    url: SafeHttpUrl
    optional_url: OptionalSafeHttpUrl = None


def test_theme_enum_and_normalization() -> None:
    """Theme names normalize from human-friendly strings to canonical enum values."""
    assert normalize_theme_value("Dark Professional") == "dark-professional"
    assert normalize_theme_value("light_professional") == "light-professional"
    assert ThemeName(normalize_theme_value("AURA")) is ThemeName.AURA
    assert BuiltInSection.GITHUB_STATS.value == "github_stats"


def test_valid_sample_model() -> None:
    """Valid inputs pass and strip surrounding whitespace."""
    model = _SampleModel(
        name="  Example User  ",
        username="octocat-dev",
        url="https://example.com/profile",
        optional_url="   ",
    )
    assert model.name == "Example User"
    assert model.username == "octocat-dev"
    assert model.url == "https://example.com/profile"
    assert model.optional_url is None


@pytest.mark.parametrize(
    "bad_url",
    [
        "javascript:alert(1)",
        "data:text/html,<script>alert(1)</script>",
        "ftp://example.com/file",
        "not-a-url",
        "https://",
        "https://example.com/with space",
    ],
)
def test_rejects_unsafe_or_invalid_urls(bad_url: str) -> None:
    """Unsafe schemes and malformed URLs are rejected."""
    with pytest.raises(ValidationError):
        _SampleModel(name="User", username="octocat", url=bad_url)


@pytest.mark.parametrize(
    "bad_username",
    ["", "-leading", "trailing-", "double--hyphen", "has space", "a" * 40],
)
def test_rejects_invalid_github_usernames(bad_username: str) -> None:
    """Invalid GitHub usernames fail validation."""
    with pytest.raises(ValidationError):
        _SampleModel(name="User", username=bad_username, url="https://github.com/octocat")


def test_extra_fields_forbidden() -> None:
    """Unknown fields are rejected by ProfileBaseModel."""
    with pytest.raises(ValidationError):
        _SampleModel(
            name="User",
            username="octocat",
            url="https://github.com/octocat",
            unexpected="boom",  # type: ignore[call-arg]
        )


def test_clean_string_list_deduplicates_and_strips() -> None:
    """String lists strip whitespace, drop blanks, and preserve first occurrence."""
    assert clean_string_list([" Python ", "", "Go", "Python", "  "]) == ["Python", "Go"]


def test_exception_formatting() -> None:
    """ProfileValidationError formats field-specific messages clearly."""
    detail = FieldValidationDetail(
        field="basic.github_username", message="Invalid GitHub username."
    )
    err = ProfileValidationError([detail], source="profile.yml")
    text = str(err)
    assert "profile.yml" in text
    assert "basic.github_username" in text
    assert "Invalid GitHub username." in text

    load_err = ProfileLoadError("Missing file", path="profile.yml")
    assert load_err.path == "profile.yml"
