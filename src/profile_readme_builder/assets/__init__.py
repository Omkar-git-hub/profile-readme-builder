"""SVG asset generation for GitHub profile READMEs."""

from profile_readme_builder.assets.svg import (
    THEME_PALETTES,
    generate_svg_assets,
    generate_theme_svgs,
    render_header_banner_svg,
    render_stats_card_svg,
)

__all__ = [
    "THEME_PALETTES",
    "generate_svg_assets",
    "generate_theme_svgs",
    "render_header_banner_svg",
    "render_stats_card_svg",
]
