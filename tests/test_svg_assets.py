"""Tests for SVG asset generation, escaping, and theme palettes."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from profile_readme_builder.assets import (
    generate_svg_assets,
    render_header_banner_svg,
    render_stats_card_svg,
)
from profile_readme_builder.models import BasicInfo, DisplaySettings, ProfileConfig, ThemeName


@pytest.mark.parametrize("theme", list(ThemeName))
def test_svg_banner_and_stats_valid_xml_for_all_themes(theme: ThemeName) -> None:
    """All 5 themes produce valid, parseable SVG XML."""
    profile = ProfileConfig(
        basic=BasicInfo(
            name="Example User",
            github_username="example-user",
            professional_title="Developer",
            location="Remote",
        ),
        display=DisplaySettings(theme=theme),
    )
    banner_svg = render_header_banner_svg(profile)
    stats_svg = render_stats_card_svg(profile)

    banner_root = ET.fromstring(banner_svg)  # noqa: S314
    stats_root = ET.fromstring(stats_svg)  # noqa: S314
    assert banner_root.tag.endswith("svg")
    assert stats_root.tag.endswith("svg")
    assert "Example User" in banner_svg
    assert "@example-user" in stats_svg


def test_svg_escapes_user_controlled_text() -> None:
    """Special XML/HTML characters are escaped to prevent SVG/script injection."""
    profile = ProfileConfig(
        basic=BasicInfo(
            name='<script>alert("xss")</script> & Co',
            github_username="example-user",
            professional_title='Engineer "A" <dev>',
        )
    )
    svg = render_header_banner_svg(profile)
    assert "<script>" not in svg
    assert "&lt;script&gt;" in svg
    assert "&amp; Co" in svg
    ET.fromstring(svg)  # noqa: S314


def test_generate_svg_assets_writes_files(tmp_path: Path) -> None:
    """generate_svg_assets writes banner and stats SVGs when enabled."""
    profile = ProfileConfig(
        basic=BasicInfo(name="Example User", github_username="example-user"),
    )
    assets = generate_svg_assets(profile, tmp_path)
    assert assets["banner"] == Path("assets/profile-banner.svg")
    assert assets["github_stats"] == Path("assets/github-stats.svg")
    assert (tmp_path / "assets" / "profile-banner.svg").is_file()
    assert (tmp_path / "assets" / "github-stats.svg").is_file()
