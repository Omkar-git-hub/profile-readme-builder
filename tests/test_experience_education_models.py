"""Tests for ExperienceItem and EducationItem models."""

import pytest
from pydantic import ValidationError

from profile_readme_builder.models import EducationItem, ExperienceItem


def test_experience_current_and_past() -> None:
    """ExperienceItem supports current and past roles and validates organization_url."""
    current = ExperienceItem(
        role="Software Engineer",
        organization="Example Corp",
        start_date="2024-01",
        current_position=True,
        organization_url="https://example.com",
    )
    assert current.current_position is True
    assert current.end_date is None

    past = ExperienceItem(
        role="Junior Developer",
        organization="Previous Org",
        start_date="2022-01",
        end_date="2023-12",
        description="Built backend APIs.",
    )
    assert past.end_date == "2023-12"


def test_experience_rejects_end_date_when_current() -> None:
    """Setting both current_position=True and end_date raises ValidationError."""
    with pytest.raises(ValidationError, match="end_date must be omitted"):
        ExperienceItem(
            role="Software Engineer",
            organization="Example Corp",
            start_date="2024-01",
            end_date="2025-01",
            current_position=True,
        )


def test_education_item_valid_and_missing_required() -> None:
    """EducationItem validates required fields and allows optional metadata."""
    edu = EducationItem(
        institution="Example University",
        degree="B.S.",
        field_of_study="Computer Science",
        start_date="2018",
        end_date="2022",
        description="Graduated with honors.",
    )
    assert edu.institution == "Example University"
    assert edu.field_of_study == "Computer Science"

    with pytest.raises(ValidationError):
        EducationItem(institution="Example University", degree="  ")
