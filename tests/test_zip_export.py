"""Tests for ZIP export packaging and path traversal protection."""

import zipfile
from pathlib import Path

import pytest

from profile_readme_builder import ThemeName, load_profile
from profile_readme_builder.export import export_profile_zip
from profile_readme_builder.export.zip_exporter import _safe_arcname

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_export_profile_zip_contents_and_integrity(tmp_path: Path) -> None:
    """export_profile_zip creates a valid ZIP with README.md, instructions, and SVGs."""
    profile = load_profile(REPO_ROOT / "profile.example.yml")
    zip_out = tmp_path / "dist" / "profile-export.zip"

    created = export_profile_zip(profile, zip_out, theme_override=ThemeName.NEON_CIRCUIT)
    assert created == zip_out.resolve()
    assert created.is_file()

    with zipfile.ZipFile(created, "r") as zf:
        assert zf.testzip() is None
        names = set(zf.namelist())
        assert "README.md" in names
        assert "EXPORT_INSTRUCTIONS.md" in names
        assert "assets/neon-hero.svg" in names
        assert "assets/neon-stats.svg" in names
        assert not any(name.startswith(".venv") or name.endswith("profile.yml") for name in names)

        readme_text = zf.read("README.md").decode("utf-8")
        assert "<!-- Theme: neon-circuit -->" in readme_text
        assert "https://www.gitskins.com/api/readme-reference/hero?" in readme_text


def test_safe_arcname_rejects_traversal_and_absolute_paths() -> None:
    """_safe_arcname blocks '..' traversal and absolute paths."""
    with pytest.raises(ValueError, match="Path traversal"):
        _safe_arcname(Path("../secret.txt"))

    with pytest.raises(ValueError, match="Absolute paths"):
        _safe_arcname(Path("/etc/passwd"))
