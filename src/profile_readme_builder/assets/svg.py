"""Safe, theme-aware SVG asset generator for GitHub profile READMEs."""

from dataclasses import dataclass
from html import escape
from pathlib import Path

from profile_readme_builder.models import ProfileConfig, ProjectItem, ThemeName


@dataclass(frozen=True, slots=True)
class ThemePalette:
    """Color palette for a theme's generated SVG assets."""

    bg_start: str
    bg_end: str
    border: str
    title: str
    subtitle: str
    accent: str
    muted: str
    font_family: str


THEME_PALETTES: dict[ThemeName, ThemePalette] = {
    ThemeName.AURA: ThemePalette(
        bg_start="#0b1021",
        bg_end="#1b1440",
        border="#7c3aed",
        title="#f8fafc",
        subtitle="#c4b5fd",
        accent="#2dd4bf",
        muted="#94a3b8",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.MAGAZINE: ThemePalette(
        bg_start="#fff7ed",
        bg_end="#ffedd5",
        border="#ea580c",
        title="#7c2d12",
        subtitle="#9a3412",
        accent="#ea580c",
        muted="#c2410c",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.GLASS_NEOFETCH: ThemePalette(
        bg_start="#0d1117",
        bg_end="#161b22",
        border="#38bdf8",
        title="#f0f6fc",
        subtitle="#7dd3fc",
        accent="#38bdf8",
        muted="#8b949e",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.NEON_CIRCUIT: ThemePalette(
        bg_start="#090d16",
        bg_end="#120b2e",
        border="#00ffa3",
        title="#7df9ff",
        subtitle="#00ffa3",
        accent="#7b5cff",
        muted="#a5b4fc",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.CASE_STUDY: ThemePalette(
        bg_start="#1e1b4b",
        bg_end="#312e81",
        border="#e3b25b",
        title="#fefce8",
        subtitle="#fde68a",
        accent="#e3b25b",
        muted="#cbd5e1",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
}


def _esc(value: str) -> str:
    """Escape text for safe XML/SVG embedding."""
    return escape(value, quote=True)


def _all_skills(profile: ProfileConfig) -> list[str]:
    """Collect all configured skills in display order."""
    skills: list[str] = []
    for attr in (
        "programming_languages",
        "frameworks",
        "libraries",
        "tools",
        "platforms",
        "databases",
        "technologies",
    ):
        skills.extend(getattr(profile.skills, attr))
    return skills


def render_header_banner_svg(profile: ProfileConfig) -> str:
    """Render a theme-compatible SVG header banner for the profile."""
    palette = THEME_PALETTES[profile.display.theme]
    name = _esc(profile.basic.name)
    username = _esc(f"@{profile.basic.github_username}")
    title = _esc(profile.basic.professional_title or "GitHub Profile")
    location = _esc(profile.basic.location or "")

    location_svg = (
        f'<text x="760" y="146" text-anchor="end" fill="{palette.muted}" '
        f'font-family="{palette.font_family}" font-size="13">{location}</text>'
        if location
        else ""
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 180" width="100%" '
        f'role="img" aria-label="{name} ({username})">\n'
        "  <defs>\n"
        '    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{palette.bg_start}" />\n'
        f'      <stop offset="100%" stop-color="{palette.bg_end}" />\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        '  <rect x="1" y="1" width="798" height="178" rx="12" fill="url(#bg-grad)" '
        f'stroke="{palette.border}" stroke-width="1.5" />\n'
        f'  <rect x="32" y="34" width="6" height="112" rx="3" fill="{palette.accent}" />\n'
        f'  <text x="56" y="74" fill="{palette.title}" font-family="{palette.font_family}" '
        f'font-size="30" font-weight="700">{name}</text>\n'
        f'  <text x="56" y="104" fill="{palette.subtitle}" font-family="{palette.font_family}" '
        f'font-size="17" font-weight="500">{title}</text>\n'
        f'  <text x="56" y="146" fill="{palette.accent}" font-family="{palette.font_family}" '
        f'font-size="14" font-weight="600">{username}</text>\n'
        f"  {location_svg}\n"
        "</svg>\n"
    )


def render_stats_card_svg(profile: ProfileConfig) -> str:
    """Render a local GitHub stats configuration summary SVG card."""
    palette = THEME_PALETTES[profile.display.theme]
    stats = profile.display.github_stats
    username = _esc(f"@{profile.basic.github_username}")

    items: list[str] = []
    if stats.show_stars:
        items.append("Stars")
    if stats.show_forks:
        items.append("Forks")
    if stats.show_languages:
        items.append(f"Top {stats.max_languages} Languages")
    if stats.show_contributions:
        items.append("Contributions")
    if stats.show_streak:
        items.append("Streak")

    summary = _esc(" • ".join(items) if items else "GitHub Statistics Enabled")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 110" width="100%" '
        f'role="img" aria-label="GitHub Stats Summary for {username}">\n'
        f'  <rect x="1" y="1" width="798" height="108" rx="10" fill="{palette.bg_start}" '
        f'stroke="{palette.border}" stroke-width="1.5" />\n'
        f'  <text x="28" y="42" fill="{palette.title}" font-family="{palette.font_family}" '
        f'font-size="18" font-weight="600">GitHub Statistics ({username})</text>\n'
        f'  <text x="28" y="74" fill="{palette.subtitle}" font-family="{palette.font_family}" '
        f'font-size="14">{summary}</text>\n'
        "</svg>\n"
    )


def _render_aura_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.AURA]
    name = _esc(profile.basic.name)
    user = _esc(profile.basic.github_username)
    role = _esc(profile.basic.professional_title or "Developer")
    loc = _esc(profile.basic.location or "Remote")
    skills = _all_skills(profile)[:6]
    skill_text = _esc("  •  ".join(skills) if skills else "Software Engineering")
    proj_names = _esc("  |  ".join(pr.name for pr in profile.projects[:4]) or "Open Source")

    hero = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 220" width="100%" '
        f'role="img" aria-label="{name} cinematic profile scene">\n'
        "  <defs>\n"
        '    <linearGradient id="aura-bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#0b1021" />\n'
        '      <stop offset="50%" stop-color="#1b1440" />\n'
        '      <stop offset="100%" stop-color="#0f2942" />\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        '  <rect width="900" height="220" rx="16" fill="url(#aura-bg)" '
        f'stroke="{p.border}" stroke-width="1.5" />\n'
        '  <circle cx="760" cy="70" r="90" fill="#7c3aed" opacity="0.18" />\n'
        '  <circle cx="160" cy="180" r="110" fill="#2dd4bf" opacity="0.12" />\n'
        f'  <text x="48" y="64" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="12" letter-spacing="3">EDITORIAL SCENE · @{user}</text>\n'
        f'  <text x="48" y="118" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="40" font-weight="700">{name}</text>\n'
        f'  <text x="48" y="154" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="18">{role} · {loc}</text>\n'
        f'  <text x="48" y="190" fill="{p.muted}" font-family="{p.font_family}" '
        f'font-size="13">{len(profile.projects)} featured works</text>\n'
        "</svg>\n"
    )
    wordmark = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 72" width="100%" '
        f'role="img" aria-label="{name} wordmark">\n'
        f'  <rect width="900" height="72" rx="10" fill="#0f172a" stroke="{p.border}" '
        'stroke-opacity="0.5" />\n'
        f'  <text x="450" y="45" text-anchor="middle" fill="{p.accent}" '
        'font-family="Consolas, monospace" font-size="24" letter-spacing="6" '
        f'font-weight="700">{_esc(profile.basic.name.upper())}</text>\n'
        "</svg>\n"
    )
    highlights = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 96" width="100%" '
        f'role="img" aria-label="{name} highlights">\n'
        f'  <rect width="900" height="96" rx="12" fill="{p.bg_start}" stroke="{p.border}" />\n'
        f'  <text x="32" y="38" fill="{p.accent}" font-family="{p.font_family}" '
        'font-size="13" font-weight="700">IN THE CURRENT CUT</text>\n'
        f'  <text x="32" y="68" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="16">{skill_text}</text>\n'
        "</svg>\n"
    )
    stack = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 84" width="100%" '
        f'role="img" aria-label="{name} production palette">\n'
        f'  <rect width="900" height="84" rx="12" fill="{p.bg_end}" stroke="{p.accent}" '
        'stroke-opacity="0.6" />\n'
        f'  <text x="450" y="48" text-anchor="middle" fill="{p.title}" '
        f'font-family="{p.font_family}" font-size="16" font-weight="600">{skill_text}</text>\n'
        "</svg>\n"
    )
    projects = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 96" width="100%" '
        f'role="img" aria-label="{name} featured reel">\n'
        f'  <rect width="900" height="96" rx="12" fill="{p.bg_start}" stroke="{p.border}" />\n'
        f'  <text x="32" y="36" fill="{p.subtitle}" font-family="{p.font_family}" '
        'font-size="13" font-weight="700">FEATURED REEL</text>\n'
        f'  <text x="32" y="66" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="16">{proj_names}</text>\n'
        "</svg>\n"
    )
    # Snake contribution trail SVG
    cells = []
    for col in range(26):
        for row in range(4):
            x = 40 + col * 32
            y = 36 + row * 18
            color = "#2dd4bf" if (col + row) % 5 == 0 else ("#7c3aed" if row == 1 else "#1e293b")
            cells.append(f'<rect x="{x}" y="{y}" width="22" height="12" rx="3" fill="{color}" />')
    snake = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 124" width="100%" '
        f'role="img" aria-label="{name} contribution trail">\n'
        f'  <rect width="900" height="124" rx="12" fill="#0b1021" stroke="{p.border}" />\n'
        f'  <text x="40" y="24" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="12" font-weight="700">CONTRIBUTION TRAIL · @{user}</text>\n'
        + "".join(cells)
        + "\n</svg>\n"
    )
    chess = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 90" width="100%" '
        f'role="img" aria-label="{name} chess replay">\n'
        f'  <rect width="900" height="90" rx="12" fill="{p.bg_end}" stroke="{p.border}" />\n'
        f'  <text x="450" y="52" text-anchor="middle" fill="{p.title}" '
        f'font-family="Consolas, monospace" font-size="16">'
        f"1. e4 e5  2. Nf3 Nc6  ·  @{user}</text>\n"
        "</svg>\n"
    )
    return {
        "assets/aura-hero.svg": hero,
        "assets/aura-wordmark.svg": wordmark,
        "assets/aura-highlights.svg": highlights,
        "assets/aura-stack.svg": stack,
        "assets/aura-projects.svg": projects,
        "assets/aura-snake.svg": snake,
        "assets/aura-chess.svg": chess,
    }


def _render_mag_case_svg(project: ProjectItem, index: int) -> str:
    p = THEME_PALETTES[ThemeName.MAGAZINE]
    title = _esc(project.name)
    desc = _esc(project.description[:110] + ("…" if len(project.description) > 110 else ""))
    tags = _esc(" · ".join(project.technology_tags[:4]) or "Open Source")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 128" width="100%" '
        f'role="img" aria-label="{title}: {desc}">\n'
        f'  <rect x="1" y="1" width="898" height="126" rx="10" fill="{p.bg_start}" '
        f'stroke="{p.border}" stroke-width="1.5" />\n'
        f'  <text x="28" y="38" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="13" font-weight="700">CASE 0{index + 1}</text>\n'
        f'  <text x="108" y="38" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="22" font-weight="700">{title}</text>\n'
        f'  <text x="28" y="72" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="15">{desc}</text>\n'
        f'  <text x="28" y="104" fill="{p.muted}" font-family="{p.font_family}" '
        f'font-size="13">{tags}</text>\n'
        "</svg>\n"
    )


def _render_magazine_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.MAGAZINE]
    name = _esc(profile.basic.name)
    user = _esc(profile.basic.github_username)
    role = _esc(profile.basic.professional_title or "Editorial Profile")
    bio = _esc(profile.basic.bio or "")
    skills = _all_skills(profile)[:6]
    langs = _esc("  ·  ".join(skills) if skills else "Python · TypeScript")

    svgs: dict[str, str] = {
        "assets/mag-cover.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 220" width="100%" '
            f'role="img" aria-label="{name}: {role}">\n'
            f'  <rect width="900" height="220" rx="12" fill="{p.bg_start}" '
            f'stroke="{p.border}" stroke-width="2" />\n'
            f'  <text x="40" y="46" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="13" letter-spacing="3" font-weight="700">ISSUE · @{user.upper()}</text>\n'
            f'  <text x="40" y="112" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="44" font-weight="700">{name}</text>\n'
            f'  <text x="40" y="152" fill="{p.subtitle}" font-family="{p.font_family}" '
            f'font-size="19">{role}</text>\n'
            f'  <text x="40" y="186" fill="{p.muted}" font-family="{p.font_family}" '
            f'font-size="14">{bio}</text>\n'
            "</svg>\n"
        ),
        "assets/mag-shelf.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 68" width="100%" '
            f'role="img" aria-label="Things I built">\n'
            f'  <rect width="900" height="68" rx="8" fill="{p.bg_end}" stroke="{p.border}" />\n'
            f'  <text x="28" y="42" fill="{p.title}" font-family="{p.font_family}" '
            'font-size="22" font-weight="700">Things I built</text>\n'
            "</svg>\n"
        ),
        "assets/mag-langs.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 84" width="100%" '
            f'role="img" aria-label="Most used: {langs}">\n'
            f'  <rect width="900" height="84" rx="10" fill="{p.bg_start}" stroke="{p.border}" />\n'
            f'  <text x="28" y="34" fill="{p.accent}" font-family="{p.font_family}" '
            'font-size="12" font-weight="700">MOST USED</text>\n'
            f'  <text x="28" y="62" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="16" font-weight="600">{langs}</text>\n'
            "</svg>\n"
        ),
    }
    for idx, project in enumerate(profile.projects[:4]):
        svgs[f"assets/mag-case-{idx}.svg"] = _render_mag_case_svg(project, idx)
    return svgs


def _render_glass_neofetch_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.GLASS_NEOFETCH]
    name = _esc(profile.basic.name)
    user = _esc(profile.basic.github_username)
    role = _esc(profile.basic.professional_title or "Developer")
    loc = _esc(profile.basic.location or "Remote")
    langs = _esc(", ".join(profile.skills.programming_languages[:5]) or "Python")
    tools = _esc(", ".join((profile.skills.frameworks + profile.skills.tools)[:5]) or "Git")

    card = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 240" width="100%" '
        f'role="img" aria-label="{name}: neofetch-style profile card">\n'
        f'  <rect width="900" height="240" rx="14" fill="{p.bg_start}" stroke="{p.border}" '
        'stroke-width="1.5" />\n'
        f'  <rect x="24" y="24" width="220" height="192" rx="10" fill="{p.bg_end}" '
        f'stroke="{p.border}" stroke-opacity="0.5" />\n'
        f'  <text x="134" y="106" text-anchor="middle" fill="{p.accent}" '
        'font-family="Consolas, monospace" font-size="38" font-weight="700">&gt;_</text>\n'
        f'  <text x="134" y="148" text-anchor="middle" fill="{p.title}" '
        f'font-family="Consolas, monospace" font-size="14">@{user}</text>\n'
        f'  <text x="276" y="48" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="16" font-weight="700">{user}@github</text>\n'
        f'  <text x="276" y="72" fill="{p.muted}" font-family="{p.font_family}" '
        'font-size="13">------------------------------------------</text>\n'
        f'  <text x="276" y="98" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="14">Name:     {name}</text>\n'
        f'  <text x="276" y="124" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="14">Role:     {role}</text>\n'
        f'  <text x="276" y="150" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="14">Location: {loc}</text>\n'
        f'  <text x="276" y="176" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="14">Langs:    {langs}</text>\n'
        f'  <text x="276" y="202" fill="{p.muted}" font-family="{p.font_family}" '
        f'font-size="14">Tools:    {tools}</text>\n'
        "</svg>\n"
    )
    return {"assets/glass-neofetch.svg": card}


def _render_neon_circuit_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.NEON_CIRCUIT]
    name = _esc(profile.basic.name)
    user = _esc(profile.basic.github_username)
    role = _esc(profile.basic.professional_title or "Developer")
    loc = _esc(profile.basic.location or "Remote")

    hero = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 180" width="100%" '
        f'role="img" aria-label="{name} profile banner">\n'
        f'  <rect width="900" height="180" rx="14" fill="{p.bg_start}" stroke="{p.border}" '
        'stroke-width="2" />\n'
        f'  <path d="M24 30 H180 M720 150 H876" stroke="{p.accent}" stroke-width="2" />\n'
        f'  <text x="450" y="82" text-anchor="middle" fill="{p.title}" '
        f'font-family="{p.font_family}" font-size="34" font-weight="700">{name}</text>\n'
        f'  <text x="450" y="122" text-anchor="middle" fill="{p.subtitle}" '
        f'font-family="{p.font_family}" font-size="16">{role} · {loc}</text>\n'
        "</svg>\n"
    )
    divider = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 16" width="100%" '
        'role="img" aria-label="Section divider">\n'
        '  <line x1="20" y1="8" x2="880" y2="8" stroke="#7b5cff" stroke-width="2" />\n'
        '  <circle cx="450" cy="8" r="4" fill="#00ffa3" />\n'
        "</svg>\n"
    )
    stats = render_stats_card_svg(profile)
    heatmap = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 100" width="100%" '
        f'role="img" aria-label="Contribution activity for @{user}">\n'
        f'  <rect width="900" height="100" rx="10" fill="{p.bg_end}" stroke="{p.accent}" />\n'
        f'  <text x="32" y="42" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="16" font-weight="700">NEON ACTIVITY MATRIX · @{user}</text>\n'
        f'  <text x="32" y="72" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="13">{len(profile.projects)} repositories configured in profile.yml</text>\n'
        "</svg>\n"
    )
    return {
        "assets/neon-hero.svg": hero,
        "assets/neon-divider.svg": divider,
        "assets/neon-stats.svg": stats,
        "assets/neon-heatmap.svg": heatmap,
    }


def _render_case_study_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.CASE_STUDY]
    name = _esc(profile.basic.name)
    user = _esc(profile.basic.github_username)
    role = _esc(profile.basic.professional_title or "Engineer")
    loc = _esc(profile.basic.location or "Remote")

    svgs: dict[str, str] = {
        "assets/case-hero.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 190" width="100%" '
            f'role="img" aria-label="{name} — {role}">\n'
            f'  <rect width="900" height="190" rx="12" fill="{p.bg_start}" '
            f'stroke="{p.border}" stroke-width="2" />\n'
            f'  <text x="40" y="54" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="13" letter-spacing="2">CASE STUDY · @{user}</text>\n'
            f'  <text x="40" y="106" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="36" font-weight="700">{name}</text>\n'
            f'  <text x="40" y="144" fill="{p.subtitle}" font-family="{p.font_family}" '
            f'font-size="17">{role} · {loc}</text>\n'
            "</svg>\n"
        ),
        "assets/case-proof.svg": render_stats_card_svg(profile),
        "assets/case-commits.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 96" width="100%" '
            f'role="img" aria-label="{name} commit log">\n'
            f'  <rect width="900" height="96" rx="10" fill="{p.bg_end}" stroke="{p.border}" />\n'
            f'  <text x="32" y="42" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="17" font-weight="700">Commit Log · @{user}</text>\n'
            f'  <text x="32" y="70" fill="{p.subtitle}" font-family="{p.font_family}" '
            'font-size="14">A year of building and shipping software.</text>\n'
            "</svg>\n"
        ),
        "assets/case-sign.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 72" width="100%" '
            f'role="img" aria-label="{name}">\n'
            f'  <rect width="900" height="72" rx="10" fill="{p.bg_start}" stroke="{p.border}" />\n'
            f'  <text x="450" y="44" text-anchor="middle" fill="{p.accent}" '
            f'font-family="{p.font_family}" font-size="20" font-weight="700">{name}</text>\n'
            "</svg>\n"
        ),
    }
    chapters = [
        ("01", "About", f"Hello, I'm {profile.basic.name}."),
        ("02", "Selected work", "Products, not assignments."),
        ("03", "Toolkit", "The tools I reach for."),
        ("04", "Commit log", "A year of building."),
        ("05", "Connect", "Let's build something worth explaining."),
    ]
    for num, title, sub in chapters:
        svgs[f"assets/case-chapter-{num}.svg"] = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 76" width="100%" '
            f'role="img" aria-label="{num} {title} — {_esc(sub)}">\n'
            f'  <rect width="900" height="76" rx="10" fill="{p.bg_end}" stroke="{p.border}" />\n'
            f'  <text x="28" y="34" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="13" font-weight="700">{num} · {_esc(title.upper())}</text>\n'
            f'  <text x="28" y="58" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="16">{_esc(sub)}</text>\n'
            "</svg>\n"
        )
    for idx, project in enumerate(profile.projects[:4], start=1):
        svgs[f"assets/case-project-{idx}.svg"] = _render_mag_case_svg(project, idx - 1)
    return svgs


def generate_theme_svgs(profile: ProfileConfig) -> dict[str, str]:
    """Generate all theme-specific SVG strings keyed by relative POSIX path."""
    theme = profile.display.theme
    if theme is ThemeName.AURA:
        svgs = _render_aura_svgs(profile)
    elif theme is ThemeName.MAGAZINE:
        svgs = _render_magazine_svgs(profile)
    elif theme is ThemeName.GLASS_NEOFETCH:
        svgs = _render_glass_neofetch_svgs(profile)
    elif theme is ThemeName.NEON_CIRCUIT:
        svgs = _render_neon_circuit_svgs(profile)
    else:
        svgs = _render_case_study_svgs(profile)

    # Always include canonical banner/stats keys for backward compatibility
    svgs.setdefault("assets/profile-banner.svg", render_header_banner_svg(profile))
    if profile.display.is_section_visible("github_stats") and profile.display.github_stats.enabled:
        svgs.setdefault("assets/github-stats.svg", render_stats_card_svg(profile))
    return svgs


def generate_svg_assets(profile: ProfileConfig, output_dir: Path) -> dict[str, Path]:
    """Generate required SVG assets under output_dir/assets and return relative paths."""
    output_dir.mkdir(parents=True, exist_ok=True)
    svg_map = generate_theme_svgs(profile)
    generated: dict[str, Path] = {}

    for rel_posix, content in svg_map.items():
        target = output_dir / rel_posix
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        generated[rel_posix] = Path(rel_posix)

    # Preserve legacy dict keys for callers inspecting 'banner' / 'github_stats'
    generated["banner"] = Path("assets/profile-banner.svg")
    if "assets/github-stats.svg" in svg_map:
        generated["github_stats"] = Path("assets/github-stats.svg")

    return generated
