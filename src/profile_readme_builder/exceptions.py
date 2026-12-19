"""Custom exceptions for profile configuration loading and validation."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class FieldValidationDetail:
    """Structured detail for a single field validation error."""

    field: str
    message: str
    value: Any = None
    error_type: str = "value_error"

    def format_line(self) -> str:
        """Return a human-readable single-line description of the error."""
        location = self.field or "<root>"
        return f"- {location}: {self.message}"


class ProfileConfigError(Exception):
    """Base exception for all profile configuration errors."""


class ProfileLoadError(ProfileConfigError):
    """Raised when a profile YAML file cannot be read or safely parsed."""

    def __init__(self, message: str, *, path: str | None = None) -> None:
        self.path = path
        super().__init__(message)


@dataclass
class _ErrorSummary:
    details: list[FieldValidationDetail] = field(default_factory=list)


class ProfileValidationError(ProfileConfigError):
    """Raised when profile data fails schema or domain validation."""

    def __init__(
        self,
        errors: list[FieldValidationDetail],
        *,
        source: str | None = None,
    ) -> None:
        self.errors = errors
        self.source = source
        header = (
            f"Profile validation failed for '{source}' with {len(errors)} error(s):"
            if source
            else f"Profile validation failed with {len(errors)} error(s):"
        )
        lines = [header, *(err.format_line() for err in errors)]
        super().__init__("\n".join(lines))
