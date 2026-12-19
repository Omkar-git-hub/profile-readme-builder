"""Basic information and About section Pydantic models."""

from pydantic import Field

from profile_readme_builder.models.base import (
    GitHubUsername,
    NonEmptyStr,
    OptionalCleanStr,
    OptionalSafeHttpUrl,
    ProfileBaseModel,
)


class BasicInfo(ProfileBaseModel):
    """Core identity and header fields for a GitHub profile."""

    name: NonEmptyStr = Field(..., description="Display name shown in the profile header.")
    github_username: GitHubUsername = Field(
        ..., description="GitHub handle (must match the profile repository name)."
    )
    professional_title: OptionalCleanStr = Field(
        default=None, description="Headline role or professional title."
    )
    bio: OptionalCleanStr = Field(default=None, description="Short one-line bio.")
    location: OptionalCleanStr = Field(default=None, description="City, region, or timezone.")
    avatar_url: OptionalSafeHttpUrl = Field(
        default=None, description="Optional HTTP(S) URL for a profile avatar image."
    )
    introduction: OptionalCleanStr = Field(
        default=None, description="Optional introductory paragraph."
    )


class AboutSection(ProfileBaseModel):
    """About section configuration."""

    heading: NonEmptyStr = Field(default="About Me", description="Heading for the About section.")
    description: OptionalCleanStr = Field(
        default=None, description="Primary narrative for the About section."
    )
    custom_content: OptionalCleanStr = Field(
        default=None, description="Additional Markdown-safe custom content."
    )
