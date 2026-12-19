"""Smoke tests for package metadata."""

from profile_readme_builder import __version__


def test_package_version_is_defined() -> None:
    """Ensure the package exposes a non-empty version string."""
    assert isinstance(__version__, str)
    assert __version__ == "0.1.0"
