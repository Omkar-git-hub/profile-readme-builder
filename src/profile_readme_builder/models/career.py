"""Experience and Education Pydantic models."""

from typing import Self

from pydantic import Field, model_validator

from profile_readme_builder.models.base import (
    NonEmptyStr,
    OptionalCleanStr,
    OptionalSafeHttpUrl,
    ProfileBaseModel,
)


class ExperienceItem(ProfileBaseModel):
    """Work or open-source experience entry."""

    role: NonEmptyStr = Field(..., description="Job title or role.")
    organization: NonEmptyStr = Field(..., description="Company or organization name.")
    description: OptionalCleanStr = Field(default=None, description="Summary of responsibilities.")
    start_date: NonEmptyStr = Field(..., description="Start date (e.g. '2024-01' or 'Jan 2024').")
    end_date: OptionalCleanStr = Field(
        default=None, description="End date; omit when current_position is true."
    )
    current_position: bool = Field(default=False, description="True if this is an ongoing role.")
    organization_url: OptionalSafeHttpUrl = Field(
        default=None, description="Optional HTTP(S) URL for the organization."
    )

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        """Ensure current_position=True does not also specify an end_date."""
        if self.current_position and self.end_date is not None:
            raise ValueError("end_date must be omitted when current_position is true.")
        return self


class EducationItem(ProfileBaseModel):
    """Academic or formal education entry."""

    institution: NonEmptyStr = Field(..., description="School, university, or institute name.")
    degree: NonEmptyStr = Field(..., description="Degree or credential earned.")
    field_of_study: OptionalCleanStr = Field(default=None, description="Major or focus area.")
    start_date: OptionalCleanStr = Field(default=None, description="Start date or year.")
    end_date: OptionalCleanStr = Field(default=None, description="Graduation or end date.")
    description: OptionalCleanStr = Field(
        default=None, description="Optional highlights or coursework."
    )
