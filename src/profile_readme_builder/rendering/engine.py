"""Jinja2 README rendering engine consuming validated ProfileConfig."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader

from profile_readme_builder.assets import generate_svg_assets
from profile_readme_builder.models import ProfileConfig, ThemeName

THEMES_DIR = Path(__file__).resolve().parent / "themes"
SECTIONS_DIR = Path(__file__).resolve().parent / "sections"

_SKILL_LABELS: tuple[tuple[str, str], ...] = (
    ("programming_languages", "Languages"),
    ("frameworks", "Frameworks"),
    ("libraries", "Libraries"),
    ("tools", "Tools"),
    ("platforms", "Platforms"),
    ("databases", "Databases"),
    ("technologies", "Technologies"),
)


@dataclass(frozen=True, slots=True)
class GenerationResult:
    """Result of generating a profile README and its SVG assets."""

    readme_path: Path
    readme_content: str
    asset_paths: dict[str, Path]


def _sanitize_markdown_text(value: str | None) -> str:
    """Strip unsafe raw HTML script/iframe tags from user-controlled text."""
    if not value:
        return ""
    cleaned = re.sub(r"<\s*/?\s*(script|iframe|object|embed)\b[^>]*>", "", value, flags=re.I)
    return cleaned.strip()


def _build_jinja_env() -> Environment:
    """Create the Jinja2 environment configured for Markdown rendering."""
    env = Environment(
        loader=FileSystemLoader([str(THEMES_DIR), str(SECTIONS_DIR)]),
        autoescape=False,  # noqa: S701 - rendering Markdown, not HTML
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["safe_md"] = _sanitize_markdown_text
    return env


def _build_skill_groups(profile: ProfileConfig) -> list[tuple[str, list[str]]]:
    """Return non-empty (label, items) tuples for configured skills."""
    groups: list[tuple[str, list[str]]] = []
    for attr, label in _SKILL_LABELS:
        items = getattr(profile.skills, attr)
        if items:
            groups.append((label, items))
    return groups


def _build_social_items(profile: ProfileConfig) -> list[tuple[str, str]]:
    """Return non-empty (label, url) tuples for configured social links."""
    items: list[tuple[str, str]] = []
    for attr, label in (
        ("github", "GitHub"),
        ("linkedin", "LinkedIn"),
        ("portfolio", "Portfolio"),
        ("personal_website", "Website"),
    ):
        url = getattr(profile.social, attr)
        if url:
            items.append((label, url))
    for link in profile.social.custom_links:
        items.append((link.label, link.url))
    return items


def render_readme(
    profile: ProfileConfig,
    *,
    theme_override: ThemeName | None = None,
    asset_paths: dict[str, Path] | None = None,
) -> str:
    """Render a GitHub-compatible README.md string from a validated ProfileConfig."""
    active_theme = theme_override or profile.display.theme
    env = _build_jinja_env()
    template = env.get_template(f"{active_theme.value}.md.j2")

    resolved_assets = {
        key: path.as_posix()
        for key, path in (
            asset_paths
            or {
                "banner": Path("assets/profile-banner.svg"),
                "github_stats": Path("assets/github-stats.svg"),
            }
        ).items()
    }

    context: dict[str, Any] = {
        "profile": profile,
        "theme": active_theme.value,
        "sections": profile.visible_sections(),
        "skill_groups": _build_skill_groups(profile),
        "social_items": _build_social_items(profile),
        "featured_projects": profile.featured_projects(),
        "other_projects": [p for p in profile.projects if not p.featured],
        "assets": resolved_assets,
        "custom_sections_by_id": {s.id: s for s in profile.display.custom_sections},
    }
    rendered = template.render(**context)
    # Collapse excessive blank lines while preserving clean trailing newline
    normalized = re.sub(r"\n{3,}", "\n\n", rendered).strip() + "\n"
    return normalized


def generate_profile(
    profile: ProfileConfig,
    output_dir: Path,
    *,
    theme_override: ThemeName | None = None,
) -> GenerationResult:
    """Generate README.md and required SVG assets into output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    effective_profile = (
        profile.model_copy(
            update={"display": profile.display.model_copy(update={"theme": theme_override})}
        )
        if theme_override is not None
        else profile
    )

    asset_paths = generate_svg_assets(effective_profile, output_dir)
    readme_content = render_readme(
        effective_profile,
        theme_override=theme_override,
        asset_paths=asset_paths,
    )
    readme_path = output_dir / "README.md"
    readme_path.write_text(readme_content, encoding="utf-8")

    return GenerationResult(
        readme_path=readme_path,
        readme_content=readme_content,
        asset_paths=asset_paths,
    )
