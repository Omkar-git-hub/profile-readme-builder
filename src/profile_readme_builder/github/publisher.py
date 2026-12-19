"""Safe local-to-profile-repo publishing preparation (never auto-publishes)."""

import shutil
from dataclasses import dataclass
from pathlib import Path

from profile_readme_builder.models import ProfileConfig


class PublishValidationError(ValueError):
    """Raised when destination profile repository validation fails."""


@dataclass(frozen=True, slots=True)
class PublishPlan:
    """Describes the exact generated files that would be copied to a profile repo."""

    target_repo_dir: Path
    files_to_copy: list[tuple[Path, Path]]


def validate_profile_repo_name(profile: ProfileConfig, target_repo_dir: Path) -> None:
    """Ensure the destination repository directory matches <github_username>."""
    expected = profile.basic.github_username
    actual = target_repo_dir.resolve().name
    if actual != expected:
        raise PublishValidationError(
            f"Destination repository directory must be named '{expected}', got '{actual}'."
        )


def stage_publish_files(
    profile: ProfileConfig,
    generated_dir: Path,
    target_repo_dir: Path,
    *,
    overwrite: bool = False,
) -> PublishPlan:
    """Copy only generated README.md and assets/*.svg into a local profile repo clone."""
    validate_profile_repo_name(profile, target_repo_dir)
    resolved_target = target_repo_dir.resolve()
    if not resolved_target.is_dir():
        raise PublishValidationError(
            f"Target repository directory does not exist: {resolved_target}"
        )

    readme_src = generated_dir / "README.md"
    if not readme_src.is_file():
        raise PublishValidationError("Generated README.md not found; run generate first.")

    readme_dst = resolved_target / "README.md"
    if readme_dst.exists() and not overwrite:
        raise PublishValidationError(
            "Target README.md already exists. Pass overwrite=True to replace it."
        )

    copies: list[tuple[Path, Path]] = [(readme_src, readme_dst)]
    assets_src = generated_dir / "assets"
    if assets_src.is_dir():
        for svg_file in sorted(assets_src.glob("*.svg")):
            copies.append((svg_file, resolved_target / "assets" / svg_file.name))

    for src, dst in copies:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    return PublishPlan(target_repo_dir=resolved_target, files_to_copy=copies)
