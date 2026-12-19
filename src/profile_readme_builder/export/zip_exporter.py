"""Safe ZIP archive exporter for generated README.md and SVG assets."""

import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from profile_readme_builder.models import ProfileConfig, ThemeName
from profile_readme_builder.rendering import generate_profile

_EXPORT_INSTRUCTIONS_TEMPLATE = """# Exported GitHub Profile README

This archive contains your generated `README.md` and SVG assets.

## How to Publish

1. Create or open your GitHub profile repository named `{username}/{username}`.
2. Copy `README.md` and the `assets/` directory into the root of that repository.
3. Commit and push your changes to GitHub.
"""


def _safe_arcname(rel_path: Path) -> str:
    """Validate and normalize a relative path into a safe POSIX ZIP arcname."""
    if rel_path.is_absolute() or rel_path.as_posix().startswith("/"):
        raise ValueError(f"Absolute paths are not allowed in ZIP archive: {rel_path}")
    posix = PurePosixPath(*rel_path.parts)
    if ".." in posix.parts:
        raise ValueError(f"Path traversal is not allowed in ZIP archive: {rel_path}")
    return posix.as_posix()


def export_profile_zip(
    profile: ProfileConfig,
    zip_path: Path,
    *,
    theme_override: ThemeName | None = None,
) -> Path:
    """Generate profile README + SVG assets and package them into a clean ZIP archive."""
    resolved_zip = zip_path.resolve()
    resolved_zip.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp_dir:
        staging_dir = Path(tmp_dir)
        result = generate_profile(profile, staging_dir, theme_override=theme_override)

        instructions_path = staging_dir / "EXPORT_INSTRUCTIONS.md"
        instructions_path.write_text(
            _EXPORT_INSTRUCTIONS_TEMPLATE.format(username=profile.basic.github_username),
            encoding="utf-8",
        )

        unique_assets = sorted(set(result.asset_paths.values()))
        files_to_pack: list[Path] = [
            result.readme_path,
            instructions_path,
            *(staging_dir / asset_rel for asset_rel in unique_assets),
        ]

        with zipfile.ZipFile(resolved_zip, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            for file_path in files_to_pack:
                rel = file_path.relative_to(staging_dir)
                arcname = _safe_arcname(rel)
                zf.write(file_path, arcname=arcname)

    return resolved_zip
