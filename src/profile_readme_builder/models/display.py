"""Social links, custom sections, GitHub stats, and display settings models."""

import re
from typing import Annotated, Self

from pydantic import AfterValidator, BeforeValidator, Field, model_validator

from profile_readme_builder.models.base import (
    BuiltInSection,
    NonEmptyStr,
    OptionalSafeHttpUrl,
    ProfileBaseModel,
    SafeHttpUrl,
    ThemeName,
    normalize_theme_value,
    strip_str,
)

SECTION_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,49}$")

DEFAULT_SECTION_ORDER: list[str] = [
    BuiltInSection.BASIC.value,
    BuiltInSection.ABOUT.value,
    BuiltInSection.SKILLS.value,
    BuiltInSection.PROJECTS.value,
    BuiltInSection.EXPERIENCE.value,
    BuiltInSection.EDUCATION.value,
    BuiltInSection.GITHUB_STATS.value,
    BuiltInSection.SOCIAL.value,
]

BUILTIN_SECTION_IDS: frozenset[str] = frozenset(section.value for section in BuiltInSection)


def default_section_visibility() -> dict[str, bool]:
    """Return default visibility mapping with all built-in sections enabled."""
    return {section.value: True for section in BuiltInSection}


def validate_custom_section_id(value: str) -> str:
    """Validate custom section slug format and prevent collision with built-in sections."""
    normalized = value.lower()
    if not SECTION_ID_RE.match(normalized):
        raise ValueError(
            "Custom section id must be 1-50 lowercase alphanumeric characters, "
            "hyphens, or underscores, starting with a letter or digit."
        )
    if normalized in BUILTIN_SECTION_IDS:
        raise ValueError(f"Custom section id '{normalized}' collides with a built-in section name.")
    return normalized


CustomSectionId = Annotated[
    str,
    BeforeValidator(strip_str),
    AfterValidator(validate_custom_section_id),
]
ValidatedTheme = Annotated[ThemeName, BeforeValidator(normalize_theme_value)]


class CustomLink(ProfileBaseModel):
    """Additional labeled social or external link."""

    label: NonEmptyStr = Field(..., description="Display label for the link.")
    url: SafeHttpUrl = Field(..., description="HTTP(S) destination URL.")


class SocialLinks(ProfileBaseModel):
    """Social and web presence links."""

    github: OptionalSafeHttpUrl = Field(default=None, description="GitHub profile URL.")
    linkedin: OptionalSafeHttpUrl = Field(default=None, description="LinkedIn profile URL.")
    portfolio: OptionalSafeHttpUrl = Field(default=None, description="Portfolio website URL.")
    personal_website: OptionalSafeHttpUrl = Field(
        default=None, description="Personal website or blog URL."
    )
    custom_links: list[CustomLink] = Field(
        default_factory=list, description="Additional labeled HTTP(S) links."
    )


class GitHubStatsSettings(ProfileBaseModel):
    """Display preferences for GitHub statistics."""

    enabled: bool = Field(default=True, description="Whether to show GitHub statistics.")
    show_stars: bool = Field(default=True, description="Include total repository stars.")
    show_forks: bool = Field(default=True, description="Include total repository forks.")
    show_languages: bool = Field(default=True, description="Include top programming languages.")
    show_contributions: bool = Field(
        default=True, description="Include public contribution summary when available."
    )
    show_streak: bool = Field(
        default=False, description="Include contribution streak when available."
    )
    max_languages: int = Field(
        default=6, ge=1, le=20, description="Maximum number of languages to display."
    )


class CustomSection(ProfileBaseModel):
    """User-defined custom README section."""

    id: CustomSectionId = Field(..., description="Unique slug identifier for ordering/visibility.")
    title: NonEmptyStr = Field(..., description="Section heading.")
    content: NonEmptyStr = Field(..., description="Section body content.")
    enabled: bool = Field(default=True, description="Whether this custom section is enabled.")
    order: int | None = Field(
        default=None,
        ge=0,
        description="Optional numeric sort hint when not listed in section_ordering.",
    )


class DisplaySettings(ProfileBaseModel):
    """Theme, section visibility, section ordering, and custom section settings."""

    theme: ValidatedTheme = Field(
        default=ThemeName.DARK_PROFESSIONAL, description="Selected README visual theme."
    )
    section_visibility: dict[str, bool] = Field(
        default_factory=default_section_visibility,
        description="Per-section visibility toggles.",
    )
    section_ordering: list[str] = Field(
        default_factory=lambda: list(DEFAULT_SECTION_ORDER),
        description="Ordered list of built-in and custom section IDs.",
    )
    github_stats: GitHubStatsSettings = Field(
        default_factory=GitHubStatsSettings,
        description="GitHub statistics display settings.",
    )
    custom_sections: list[CustomSection] = Field(
        default_factory=list,
        description="User-defined custom sections.",
    )

    @model_validator(mode="after")
    def validate_sections(self) -> Self:
        """Ensure custom section IDs are unique and ordering/visibility reference valid IDs."""
        custom_ids: list[str] = []
        seen_custom: set[str] = set()
        for section in self.custom_sections:
            if section.id in seen_custom:
                raise ValueError(f"Duplicate custom section id '{section.id}'.")
            seen_custom.add(section.id)
            custom_ids.append(section.id)

        allowed_ids = BUILTIN_SECTION_IDS | set(custom_ids)

        seen_order: set[str] = set()
        cleaned_order: list[str] = []
        for raw_id in self.section_ordering:
            section_id = raw_id.strip()
            if section_id not in allowed_ids:
                raise ValueError(
                    f"Unknown section '{section_id}' in section_ordering. "
                    f"Expected one of {sorted(allowed_ids)}."
                )
            if section_id in seen_order:
                raise ValueError(f"Duplicate section '{section_id}' in section_ordering.")
            seen_order.add(section_id)
            cleaned_order.append(section_id)
        object.__setattr__(self, "section_ordering", cleaned_order)

        for key in self.section_visibility:
            if key not in allowed_ids:
                raise ValueError(
                    f"Unknown section '{key}' in section_visibility. "
                    f"Expected one of {sorted(allowed_ids)}."
                )

        return self

    def is_section_visible(self, section_id: str) -> bool:
        """Return effective visibility for a built-in or custom section."""
        if section_id in self.section_visibility:
            return self.section_visibility[section_id]
        for custom in self.custom_sections:
            if custom.id == section_id:
                return custom.enabled
        return section_id in BUILTIN_SECTION_IDS

    def resolved_section_order(self) -> list[str]:
        """Return visible sections in configured order, appending enabled unlisted custom ones."""
        ordered: list[str] = [
            section_id
            for section_id in self.section_ordering
            if self.is_section_visible(section_id)
        ]
        listed = set(self.section_ordering)
        unlisted_custom = [
            section
            for section in self.custom_sections
            if section.id not in listed and self.is_section_visible(section.id)
        ]
        unlisted_custom.sort(key=lambda s: (s.order is None, s.order or 0))
        ordered.extend(section.id for section in unlisted_custom)
        return ordered
