"""Pydantic request and response schemas for the Preview Studio API."""

from typing import Any

from pydantic import BaseModel, Field


class ValidationErrorItem(BaseModel):
    """Single field-level validation error."""

    field: str
    message: str
    error_type: str = "value_error"


class ValidationResponse(BaseModel):
    """Validation result returned to the Studio UI."""

    valid: bool
    errors: list[ValidationErrorItem] = Field(default_factory=list)
    profile: dict[str, Any] | None = None
    yaml_text: str | None = None


class ProfilePayload(BaseModel):
    """JSON profile payload."""

    profile: dict[str, Any]


class YamlPayload(BaseModel):
    """Raw YAML text payload."""

    yaml_text: str


class ThemePayload(BaseModel):
    """Theme switch payload."""

    profile: dict[str, Any]
    theme: str


class VisibilityPayload(BaseModel):
    """Section visibility update payload."""

    profile: dict[str, Any]
    section_visibility: dict[str, bool]


class OrderingPayload(BaseModel):
    """Section ordering update payload."""

    profile: dict[str, Any]
    section_ordering: list[str]


class PreviewResponse(BaseModel):
    """Rendered Markdown and SVG preview response."""

    markdown: str
    theme: str
    banner_svg: str
    stats_svg: str | None = None
    assets_svg: dict[str, str] = Field(default_factory=dict)


class GenerateResponse(BaseModel):
    """Result of generating README.md and SVG assets in the workspace."""

    readme_filename: str
    asset_filenames: list[str]
    message: str
