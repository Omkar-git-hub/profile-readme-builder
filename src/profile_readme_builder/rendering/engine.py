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
    """Build dynamic, URL-encoded GitSkins visual URLs from ProfileConfig."""
    username = profile.basic.github_username
    name = profile.basic.name
    role = profile.basic.professional_title or ""
    location = profile.basic.location or ""
    avatar = profile.basic.avatar_url or ""
    website = profile.social.portfolio or profile.social.personal_website or ""
    website_host = re.sub(r"^https?://", "", website).rstrip("/") if website else ""

    base_aura: dict[str, str | int] = {"username": username, "theme": "aurora", "label": name}
    if avatar:
        base_aura["avatar"] = avatar

    # Highlights items (top 3 skills or projects)
    highlight_sources = profile.skills.programming_languages[:3] or [
        p.name for p in profile.projects[:3]
    ]
    highlight_items = "|".join(
        f"{item}::{'Current focus' if idx == 0 else 'In the active build queue'}"
        for idx, item in enumerate(highlight_sources)
    )
    repos_param = ",".join(
        _extract_repo_ref(p.name, p.repository_url, username)[0] for p in profile.projects[:4]
    )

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

    mag_cases = [
        {
            "light": _gitskins_url(
                "section/mag-case",
                {
                    "username": username,
                    "i": idx,
                    "r": _extract_repo_ref(p.name, p.repository_url, username)[1],
                    "mode": "light",
                },
            ),
            "dark": _gitskins_url(
                "section/mag-case",
                {
                    "username": username,
                    "i": idx,
                    "r": _extract_repo_ref(p.name, p.repository_url, username)[1],
                    "mode": "dark",
                },
            ),
        }
        for idx, p in enumerate(profile.projects[:4])
    ]

    case_chapters = {
        "01": _gitskins_url(
            "section/case-chapter",
            {
                "username": username,
                "pal": "ink",
                "n": "01",
                "t": "About",
                "s": f"Hello, I'm {name}.",
            },
        ),
        "02": _gitskins_url(
            "section/case-chapter",
            {
                "username": username,
                "pal": "ink",
                "n": "02",
                "t": "Selected work",
                "s": "Products, not assignments.",
            },
        ),
        "03": _gitskins_url(
            "section/case-chapter",
            {
                "username": username,
                "pal": "ink",
                "n": "03",
                "t": "Toolkit",
                "s": "The tools I reach for.",
            },
        ),
        "04": _gitskins_url(
            "section/case-chapter",
            {
                "username": username,
                "pal": "ink",
                "n": "04",
                "t": "Commit log",
                "s": "A year of building.",
            },
        ),
        "05": _gitskins_url(
            "section/case-chapter",
            {
                "username": username,
                "pal": "ink",
                "n": "05",
                "t": "Connect",
                "s": "Let's build something worth explaining.",
            },
        ),
    }
    case_projects = [
        _gitskins_url(
            "section/case-project",
            {
                "username": username,
                "pal": "ink",
                "i": idx,
                "r": _extract_repo_ref(p.name, p.repository_url, username)[1],
            },
        )
        for idx, p in enumerate(profile.projects[:4], start=1)
    ]

    return {
        "skillicons_url": (
            f"https://skillicons.dev/icons?i={quote(skillicons_csv)}&perline=8&theme=dark"
            if skillicons_csv
            else ""
        ),
        "aura": {
            "hero_light": _gitskins_url("section/hero", {**base_aura, "mode": "light"}),
            "hero_dark": _gitskins_url("section/hero", {**base_aura, "mode": "dark"}),
            "wordmark_light": _gitskins_url(
                "section/wordmark", {**base_aura, "v": "cinematic-hero-wordmark-1", "mode": "light"}
            ),
            "wordmark_dark": _gitskins_url(
                "section/wordmark", {**base_aura, "v": "cinematic-hero-wordmark-1", "mode": "dark"}
            ),
            "highlights_light": _gitskins_url(
                "section/highlights",
                {
                    **base_aura,
                    "items": highlight_items,
                    "v": "cinematic-highlights-2",
                    "mode": "light",
                },
            ),
            "highlights_dark": _gitskins_url(
                "section/highlights",
                {
                    **base_aura,
                    "items": highlight_items,
                    "v": "cinematic-highlights-2",
                    "mode": "dark",
                },
            ),
            "stack_light": _gitskins_url(
                "section/stack", {**base_aura, "v": "cinematic-stack-2", "mode": "light"}
            ),
            "stack_dark": _gitskins_url(
                "section/stack", {**base_aura, "v": "cinematic-stack-2", "mode": "dark"}
            ),
            "projects_light": _gitskins_url(
                "section/projects",
                {**base_aura, "repos": repos_param, "v": "cinematic-projects-2", "mode": "light"},
            ),
            "projects_dark": _gitskins_url(
                "section/projects",
                {**base_aura, "repos": repos_param, "v": "cinematic-projects-2", "mode": "dark"},
            ),
            "heatmap_light": _gitskins_url(
                "section/heatmap",
                {**base_aura, "style": "snake", "v": "cinematic-snake-1", "mode": "light"},
            ),
            "heatmap_dark": _gitskins_url(
                "section/heatmap",
                {**base_aura, "style": "snake", "v": "cinematic-snake-1", "mode": "dark"},
            ),
            "chess_light": _gitskins_url(
                "section/chess", {**base_aura, "v": "cinematic-chess-1", "mode": "light"}
            ),
            "chess_dark": _gitskins_url(
                "section/chess", {**base_aura, "v": "cinematic-chess-1", "mode": "dark"}
            ),
            "social_light": _gitskins_url(
                "section/social",
                {**base_aura, "website": website_host, "mode": "light"},
            ),
            "social_dark": _gitskins_url(
                "section/social",
                {**base_aura, "website": website_host, "mode": "dark"},
            ),
        },
        "magazine": {
            "cover_light": _gitskins_url(
                "section/mag-cover", {"username": username, "avatar": avatar, "mode": "light"}
            ),
            "cover_dark": _gitskins_url(
                "section/mag-cover", {"username": username, "avatar": avatar, "mode": "dark"}
            ),
            "shelf_light": _gitskins_url(
                "section/mag-shelf", {"username": username, "mode": "light"}
            ),
            "shelf_dark": _gitskins_url(
                "section/mag-shelf", {"username": username, "mode": "dark"}
            ),
            "cases": mag_cases,
            "langs_light": _gitskins_url(
                "section/mag-langs", {"username": username, "mode": "light"}
            ),
            "langs_dark": _gitskins_url(
                "section/mag-langs", {"username": username, "mode": "dark"}
            ),
        },
        "glass_neofetch": {
            "card_light": _gitskins_url(
                "section/glass-neofetch",
                {"username": username, "theme": "github-dark", "avatar": avatar, "mode": "light"},
            ),
            "card_dark": _gitskins_url(
                "section/glass-neofetch",
                {"username": username, "theme": "github-dark", "avatar": avatar, "mode": "dark"},
            ),
        },
        "neon_circuit": {
            "hero": _gitskins_url(
                "readme-reference/hero",
                {
                    "username": username,
                    "theme": "neon",
                    "role": role,
                    "location": location,
                    "v": "readme-reference-2",
                },
            ),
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
        "case_study": {
            "hero": _gitskins_url(
                "section/case-hero",
                {
                    "username": username,
                    "pal": "ink",
                    "name": name,
                    "role": role,
                    "tag": profile.basic.bio.splitlines()[0][:64] if profile.basic.bio else "",
                    "where": location,
                },
            ),
            "proof": _gitskins_url("section/case-proof", {"username": username, "pal": "ink"}),
            "chapters": case_chapters,
            "projects": case_projects,
            "commits": _gitskins_url("section/case-commits", {"username": username, "pal": "ink"}),
            "sign": _gitskins_url(
                "section/case-sign",
                {
                    "username": username,
                    "pal": "ink",
                    "name": name,
                    "tag": role,
                },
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
