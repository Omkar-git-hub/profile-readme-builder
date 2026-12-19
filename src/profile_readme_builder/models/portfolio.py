"""Skills and Projects Pydantic models."""

from pydantic import Field

from profile_readme_builder.models.base import (
    CleanStrList,
    NonEmptyStr,
    OptionalSafeHttpUrl,
    ProfileBaseModel,
)


class SkillsConfig(ProfileBaseModel):
    """Categorized technical skills for the profile."""

    programming_languages: CleanStrList = Field(default_factory=list)
    frameworks: CleanStrList = Field(default_factory=list)
    libraries: CleanStrList = Field(default_factory=list)
    tools: CleanStrList = Field(default_factory=list)
    platforms: CleanStrList = Field(default_factory=list)
    databases: CleanStrList = Field(default_factory=list)
    technologies: CleanStrList = Field(default_factory=list)

    def has_any(self) -> bool:
        """Return True if at least one skill category is non-empty."""
        return any(
            getattr(self, field_name)
            for field_name in (
                "programming_languages",
                "frameworks",
                "libraries",
                "tools",
                "platforms",
                "databases",
                "technologies",
            )
        )


class ProjectItem(ProfileBaseModel):
    """Single portfolio or open-source project entry."""

    name: NonEmptyStr = Field(..., description="Project display name.")
    description: NonEmptyStr = Field(..., description="Concise summary of the project.")
    repository_url: OptionalSafeHttpUrl = Field(
        default=None, description="HTTP(S) URL to the source repository."
    )
    demo_url: OptionalSafeHttpUrl = Field(
        default=None, description="Optional HTTP(S) URL to a live demo or docs."
    )
    technology_tags: CleanStrList = Field(
        default_factory=list, description="Technologies used in the project."
    )
    featured: bool = Field(default=False, description="Whether to highlight this project.")
