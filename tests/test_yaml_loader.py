"""Tests for safe YAML loading and field-specific validation."""

from pathlib import Path

import pytest

from profile_readme_builder import (
    ProfileLoadError,
    ProfileValidationError,
    ThemeName,
    load_profile,
    validate_profile_yaml,
)


def test_load_profile_valid_file(tmp_path: Path) -> None:
    """load_profile reads UTF-8 YAML and returns a validated ProfileConfig."""
    profile_file = tmp_path / "profile.yml"
    profile_file.write_text(
        """
basic:
  name: Example Developer
  github_username: example-user
  professional_title: Systems Engineer
display:
  theme: Glass Neofetch
  section_visibility:
    education: false
""",
        encoding="utf-8",
    )
    config = load_profile(profile_file)
    assert config.basic.name == "Example Developer"
    assert config.display.theme is ThemeName.GLASS_NEOFETCH
    assert config.display.is_section_visible("education") is False


def test_load_profile_missing_or_directory(tmp_path: Path) -> None:
    """Missing file or directory path raises ProfileLoadError."""
    with pytest.raises(ProfileLoadError, match="not found"):
        load_profile(tmp_path / "missing.yml")

    with pytest.raises(ProfileLoadError, match="not a file"):
        load_profile(tmp_path)


def test_safe_yaml_rejects_python_object_tags() -> None:
    """yaml.safe_load blocks unsafe Python object deserialization tags."""
    malicious = "!!python/object/apply:os.system ['echo pwned']"
    with pytest.raises(ProfileLoadError, match="Invalid YAML syntax"):
        validate_profile_yaml(malicious, source="malicious.yml")


def test_rejects_empty_or_non_mapping_yaml() -> None:
    """Empty YAML or non-mapping root (list/scalar) raises ProfileLoadError."""
    with pytest.raises(ProfileLoadError, match="empty"):
        validate_profile_yaml("   \n# comment only\n")

    with pytest.raises(ProfileLoadError, match="must be a mapping"):
        validate_profile_yaml("- item1\n- item2\n")


def test_field_specific_validation_errors() -> None:
    """ProfileValidationError exposes dotted field paths and useful error messages."""
    bad_yaml = """
basic:
  name: Example Developer
  github_username: bad--username
  avatar_url: javascript:alert(1)
projects:
  - name: Demo
    description: Valid description
    repository_url: ftp://invalid.example.com
display:
  theme: nonexistent-theme
"""
    with pytest.raises(ProfileValidationError) as exc_info:
        validate_profile_yaml(bad_yaml, source="bad.yml")

    err = exc_info.value
    fields = {detail.field for detail in err.errors}
    assert "basic.github_username" in fields
    assert "basic.avatar_url" in fields
    assert "projects[0].repository_url" in fields
    assert "display.theme" in fields
    assert "bad.yml" in str(err)
