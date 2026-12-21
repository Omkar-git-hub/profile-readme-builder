"""Jinja2 README rendering engine consuming validated ProfileConfig."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode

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


_SKILLICON_ALIASES: dict[str, str] = {
    "c++": "cpp",
    "c#": "cs",
    "node.js": "nodejs",
    "nodejs": "nodejs",
    "next.js": "nextjs",
    "nextjs": "nextjs",
    "tailwind css": "tailwind",
    "tailwindcss": "tailwind",
    "github actions": "githubactions",
    "vs code": "vscode",
    "postgresql": "postgres",
}


def _to_skillicon_id(name: str) -> str:
    """Normalize a skill name into a skillicons.dev icon identifier."""
    key = name.strip().lower()
    if key in _SKILLICON_ALIASES:
        return _SKILLICON_ALIASES[key]
    return re.sub(r"[^a-z0-9]", "", key)


def _extract_repo_ref(project_name: str, repo_url: str | None, username: str) -> tuple[str, str]:
    """Return (owner/repo, repo_name) derived from project repository_url or fallback."""
    if repo_url:
        match = re.search(r"github\.com/([^/]+)/([^/?#]+)", repo_url)
        if match:
            owner, repo = match.group(1), match.group(2).removesuffix(".git")
            return f"{owner}/{repo}", repo
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", project_name.strip()).strip("-") or "project"
    return f"{username}/{slug}", slug


def _gitskins_url(path: str, params: dict[str, str | int]) -> str:
    """Build a URL-encoded GitSkins API endpoint URL."""
    filtered = {k: str(v) for k, v in params.items() if v not in ("", None)}
    return f"https://www.gitskins.com/api/{path}?{urlencode(filtered)}"


def _build_gitskins_context(profile: ProfileConfig) -> dict[str, Any]:
    """Build dynamic, URL-encoded free/public external visual URLs from ProfileConfig."""
    username = profile.basic.github_username
    name = profile.basic.name
    role = profile.basic.professional_title or ""
    location = profile.basic.location or ""
    avatar = profile.basic.avatar_url or f"https://github.com/{username}.png"

    # Skillicons
    all_skills: list[str] = []
    for _, items in _build_skill_groups(profile):
        all_skills.extend(items)
    seen_icons: list[str] = []
    for skill in all_skills:
        icon_id = _to_skillicon_id(skill)
        if icon_id and icon_id not in seen_icons:
            seen_icons.append(icon_id)
    skillicons_csv = ",".join(seen_icons[:12])

    # Typing SVG lines for neon-circuit
    typing_lines: list[str] = []
    if role:
        typing_lines.append(role)
    if profile.basic.bio:
        typing_lines.append(profile.basic.bio.splitlines()[0][:64])
    if profile.skills.programming_languages:
        typing_lines.append("Building with " + " · ".join(profile.skills.programming_languages[:3]))
    if location:
        typing_lines.append(location)
    if not typing_lines:
        typing_lines.append(name)
    typing_params = urlencode(
        {
            "font": "Orbitron",
            "weight": "600",
            "size": "26",
            "pause": "900",
            "color": "7DF9FF",
            "center": "true",
            "vCenter": "true",
            "width": "900",
            "height": "66",
            "lines": ";".join(typing_lines),
        }
    )

    return {
        "skillicons_url": (
            f"https://skillicons.dev/icons?i={quote(skillicons_csv)}&perline=8&theme=dark"
            if skillicons_csv
            else ""
        ),
        "neon_circuit": {
            "typing_svg": f"https://readme-typing-svg.demolab.com/?{typing_params}",
            "divider": _gitskins_url(
                "readme-reference/divider",
                {"username": username, "theme": "neon", "v": "readme-reference-2"},
            ),
            "stats": _gitskins_url(
                "section/stats",
                {"username": username, "theme": "neon", "v": "neon-circuit-stats-1"},
            ),
            "heatmap_aura": _gitskins_url(
                "section/heatmap",
                {"username": username, "theme": "neon", "style": "aura"},
            ),
            "heatmap_avatar": _gitskins_url(
                "section/heatmap",
                {"username": username, "theme": "neon", "avatar": avatar},
            ),
        },
    }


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
        "gitskins": _build_gitskins_context(profile),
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
