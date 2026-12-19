"""Tests for SkillsConfig and ProjectItem models."""

import pytest
from pydantic import ValidationError

from profile_readme_builder.models import ProjectItem, SkillsConfig


def test_skills_config_defaults_and_cleaning() -> None:
    """SkillsConfig defaults to empty lists and cleans/deduplicates entries."""
    empty = SkillsConfig()
    assert empty.has_any() is False

    populated = SkillsConfig(
        programming_languages=[" Python ", "Go", "Python", ""],
        frameworks=["FastAPI"],
        databases=["PostgreSQL"],
    )
    assert populated.has_any() is True
    assert populated.programming_languages == ["Python", "Go"]
    assert populated.frameworks == ["FastAPI"]
    assert populated.tools == []


def test_project_item_valid_and_invalid_urls() -> None:
    """ProjectItem validates required fields, tags, featured flag, and URLs."""
    project = ProjectItem(
        name="Example Project",
        description="A modular CLI utility.",
        repository_url="https://github.com/example-user/example-project",
        demo_url="https://example.com/demo",
        technology_tags=["Python", "Pydantic", "Python"],
        featured=True,
    )
    assert project.featured is True
    assert project.technology_tags == ["Python", "Pydantic"]

    with pytest.raises(ValidationError):
        ProjectItem(
            name="Bad Project",
            description="Invalid repo URL.",
            repository_url="javascript:void(0)",
        )

    with pytest.raises(ValidationError):
        ProjectItem(name="", description="Missing name.")
