"""Tests for Phase 6 Developer & Technical templates."""

from pathlib import Path

import pytest

from profile_readme_builder import ThemeName
from tests.test_phase5_templates import _assert_template_works


@pytest.mark.parametrize(
    "theme",
    [
        ThemeName.MONOSPACE_CV,
    ],
)
def test_phase6_templates(theme: ThemeName, tmp_path: Path) -> None:
    """Each Phase 6 template renders cleanly across engine, CLI, and Preview Studio."""
    _assert_template_works(theme, tmp_path)
