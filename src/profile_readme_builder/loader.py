"""Safe YAML loading and field-specific profile validation."""

import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from profile_readme_builder.exceptions import (
    FieldValidationDetail,
    ProfileConfigError,
    ProfileLoadError,
    ProfileValidationError,
)
from profile_readme_builder.models import ProfileConfig


def _format_loc(loc: tuple[int | str, ...]) -> str:
    """Format a Pydantic error location tuple into a dotted path."""
    parts: list[str] = []
    for item in loc:
        if isinstance(item, int):
            if parts:
                parts[-1] = f"{parts[-1]}[{item}]"
            else:
                parts.append(f"[{item}]")
        else:
            parts.append(str(item))
    return ".".join(parts)


def parse_yaml_string(raw_yaml: str, *, source: str | None = None) -> dict[str, Any]:
    """Safely parse a YAML string and ensure the root value is a mapping."""
    try:
        loaded = yaml.safe_load(raw_yaml)
    except yaml.YAMLError as exc:
        raise ProfileLoadError(f"Invalid YAML syntax: {exc}", path=source) from exc

    if loaded is None:
        raise ProfileLoadError("Profile YAML is empty.", path=source)

    if not isinstance(loaded, dict):
        raise ProfileLoadError(
            f"Profile YAML root must be a mapping, got {type(loaded).__name__}.",
            path=source,
        )

    return loaded


def validate_profile_dict(data: Mapping[str, Any], *, source: str | None = None) -> ProfileConfig:
    """Validate a raw profile dictionary and raise field-specific errors on failure."""
    try:
        return ProfileConfig.model_validate(data)
    except ValidationError as exc:
        details = [
            FieldValidationDetail(
                field=_format_loc(err["loc"]),
                message=err["msg"],
                value=err.get("input"),
                error_type=err["type"],
            )
            for err in exc.errors()
        ]
        raise ProfileValidationError(details, source=source) from exc


def validate_profile_yaml(raw_yaml: str, *, source: str | None = None) -> ProfileConfig:
    """Safely parse and validate a profile YAML string."""
    data = parse_yaml_string(raw_yaml, source=source)
    return validate_profile_dict(data, source=source)


def load_profile(path: str | Path) -> ProfileConfig:
    """Load and validate a profile YAML file from disk."""
    file_path = Path(path)
    source = str(file_path)

    if not file_path.exists():
        raise ProfileLoadError(f"Profile file not found: '{source}'.", path=source)

    if not file_path.is_file():
        raise ProfileLoadError(f"Profile path is not a file: '{source}'.", path=source)

    try:
        raw_yaml = file_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ProfileLoadError(
            f"Failed to read profile file '{source}': {exc}", path=source
        ) from exc

    return validate_profile_yaml(raw_yaml, source=source)


def _main(argv: list[str]) -> int:
    """Validate a profile YAML file from the command line."""
    if len(argv) != 2:
        print(
            "Usage: python -m profile_readme_builder.loader <path-to-profile.yml>", file=sys.stderr
        )
        return 2

    target = Path(argv[1])
    try:
        profile = load_profile(target)
    except ProfileConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(
        f"Valid profile configuration '{target}' "
        f"(user={profile.basic.github_username}, theme={profile.display.theme.value})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv))
