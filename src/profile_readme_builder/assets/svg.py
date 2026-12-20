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
        font_family="Inter, Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.MAGAZINE: ThemePalette(
        bg_start="#fffaf3",
        bg_end="#ffedd5",
        border="#ea580c",
        title="#431407",
        subtitle="#9a3412",
        accent="#ea580c",
        muted="#7c2d12",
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
        font_family="JetBrains Mono, Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.NEON_CIRCUIT: ThemePalette(
        bg_start="#090d16",
        bg_end="#120b2e",
        border="#00ffa3",
        title="#7df9ff",
        subtitle="#00ffa3",
        accent="#7b5cff",
        muted="#a5b4fc",
        font_family="JetBrains Mono, Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.CASE_STUDY: ThemePalette(
        bg_start="#17153b",
        bg_end="#2e236c",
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


def _trunc(value: str, limit: int) -> str:
    """Safely truncate text to prevent SVG horizontal overflow."""
    if len(value) <= limit:
        return value
    return value[: max(0, limit - 1)].rstrip() + "…"


def _initials(name: str) -> str:
    """Extract up to 2 uppercase initials for an avatar monogram."""
    parts = [p[0].upper() for p in name.split() if p]
    return "".join(parts[:2]) or "P"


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


def _skill_chips_svg(
    skills: list[str],
    *,
    x_start: int,
    y: int,
    bg: str,
    border: str,
    fg: str,
    font: str,
    dot_color: str | None = None,
) -> str:
    """Render pill-shaped skill chips without overflowing 900px width."""
    chips: list[str] = []
    x = x_start
    for skill in skills[:6]:
        label = _esc(_trunc(skill, 18))
        pad = 34 if dot_color else 24
        w = max(68, len(skill) * 8 + pad)
        if x + w > 868:
            break
        dot = (
            f'<circle cx="{x + 14}" cy="{y + 14}" r="3.5" fill="{dot_color}" />'
            if dot_color
            else ""
        )
        text_x = x + (w + 8) // 2 if dot_color else x + w // 2
        chips.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" '
            f'fill="{bg}" stroke="{border}" stroke-width="1" />'
            f"{dot}"
            f'<text x="{text_x}" y="{y + 18}" text-anchor="middle" '
            f'fill="{fg}" font-family="{font}" font-size="12" font-weight="600">{label}</text>'
        )
        x += w + 10
    return "".join(chips)


def _svg_grid_defs(pattern_id: str, color: str, size: int = 28, opacity: float = 0.06) -> str:
    """Return a subtle SVG grid pattern definition."""
    return (
        f'<pattern id="{pattern_id}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">'
        f'<path d="M {size} 0 L 0 0 0 {size}" fill="none" stroke="{color}" '
        f'stroke-opacity="{opacity}" stroke-width="1" /></pattern>'
    )


def render_header_banner_svg(profile: ProfileConfig) -> str:
    """Render a theme-compatible SVG header banner for the profile."""
    palette = THEME_PALETTES[profile.display.theme]
    name = _esc(_trunc(profile.basic.name, 42))
    username = _esc(f"@{profile.basic.github_username}")
    title = _esc(_trunc(profile.basic.professional_title or "GitHub Profile", 56))
    location = _esc(_trunc(profile.basic.location or "", 32))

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
    name = _esc(_trunc(profile.basic.name, 34))
    user = _esc(profile.basic.github_username)
    role = _esc(_trunc(profile.basic.professional_title or "Developer", 44))
    loc = _esc(_trunc(profile.basic.location or "Remote", 28))
    initials = _esc(_initials(profile.basic.name))
    skills = _all_skills(profile)[:6]
    skill_chips = _skill_chips_svg(
        skills or ["Engineering"],
        x_start=28,
        y=34,
        bg="#18153d",
        border=p.accent,
        fg=p.title,
        font=p.font_family,
        dot_color=p.accent,
    )

    hero = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 208" width="100%" '
        f'role="img" aria-label="{name} cinematic profile scene">\n'
        "  <defs>\n"
        '    <linearGradient id="aura-bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#060918" />\n'
        '      <stop offset="52%" stop-color="#16113a" />\n'
        '      <stop offset="100%" stop-color="#0c243a" />\n'
        "    </linearGradient>\n"
        '    <radialGradient id="aura-orb-1" cx="50%" cy="50%" r="50%">\n'
        '      <stop offset="0%" stop-color="#7c3aed" stop-opacity="0.42" />\n'
        '      <stop offset="100%" stop-color="#7c3aed" stop-opacity="0" />\n'
        "    </radialGradient>\n"
        '    <radialGradient id="aura-orb-2" cx="50%" cy="50%" r="50%">\n'
        '      <stop offset="0%" stop-color="#2dd4bf" stop-opacity="0.30" />\n'
        '      <stop offset="100%" stop-color="#2dd4bf" stop-opacity="0" />\n'
        "    </radialGradient>\n"
        f"    {_svg_grid_defs('aura-grid', '#a78bfa', 32, 0.05)}\n"
        "  </defs>\n"
        '  <rect width="900" height="208" rx="16" fill="url(#aura-bg)" '
        f'stroke="{p.border}" stroke-width="1.5" />\n'
        '  <rect x="8" y="8" width="884" height="192" rx="12" fill="url(#aura-grid)" '
        'stroke="#2dd4bf" stroke-opacity="0.18" stroke-width="1" />\n'
        '  <circle cx="760" cy="64" r="130" fill="url(#aura-orb-1)">\n'
        '    <animate attributeName="cx" values="760;720;760" '
        'dur="9s" repeatCount="indefinite" />\n'
        "  </circle>\n"
        '  <circle cx="170" cy="172" r="120" fill="url(#aura-orb-2)">\n'
        '    <animate attributeName="cy" values="172;148;172" '
        'dur="11s" repeatCount="indefinite" />\n'
        "  </circle>\n"
        '  <g transform="translate(804,104)">\n'
        '    <circle r="48" fill="none" stroke="#7c3aed" stroke-opacity="0.55" '
        'stroke-width="1.5" stroke-dasharray="6 6">\n'
        '      <animateTransform attributeName="transform" type="rotate" from="0" to="360" '
        'dur="24s" repeatCount="indefinite" />\n'
        "    </circle>\n"
        '    <circle r="38" fill="#131033" stroke="#2dd4bf" stroke-width="2" />\n'
        f'    <text y="9" text-anchor="middle" fill="{p.accent}" '
        f'font-family="{p.font_family}" font-size="24" font-weight="700">{initials}</text>\n'
        "  </g>\n"
        f'  <text x="42" y="48" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="11" letter-spacing="2.8" font-weight="700">EDITORIAL SCENE · @{user}</text>\n'
        f'  <text x="42" y="98" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="38" font-weight="800">{name}</text>\n'
        f'  <text x="42" y="132" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="16" font-weight="500">{role} · {loc}</text>\n'
        '  <rect x="42" y="152" width="144" height="24" rx="12" fill="#18153d" '
        'stroke="#7c3aed" stroke-opacity="0.7" />\n'
        f'  <text x="114" y="168" text-anchor="middle" fill="{p.title}" '
        f'font-family="{p.font_family}" font-size="11" font-weight="600">'
        f"{len(profile.projects)} featured works</text>\n"
        '  <rect x="196" y="152" width="132" height="24" rx="12" fill="#112838" '
        'stroke="#2dd4bf" stroke-opacity="0.7" />\n'
        f'  <text x="262" y="168" text-anchor="middle" fill="{p.accent}" '
        f'font-family="{p.font_family}" font-size="11" font-weight="600">'
        f"{len(_all_skills(profile))} technologies</text>\n"
        "</svg>\n"
    )

    wordmark = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 64" width="100%" '
        f'role="img" aria-label="{name} wordmark">\n'
        "  <defs>\n"
        '    <linearGradient id="aura-wm-grad" x1="0%" y1="0%" x2="100%" y2="0%">\n'
        '      <stop offset="0%" stop-color="#c4b5fd" />\n'
        '      <stop offset="50%" stop-color="#2dd4bf">\n'
        '        <animate attributeName="offset" values="0.2;0.8;0.2" dur="5s" '
        'repeatCount="indefinite" />\n'
        "      </stop>\n"
        '      <stop offset="100%" stop-color="#7c3aed" />\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        f'  <rect width="900" height="64" rx="10" fill="#090d1e" stroke="{p.border}" '
        'stroke-opacity="0.55" />\n'
        f'  <text x="450" y="39" text-anchor="middle" fill="url(#aura-wm-grad)" '
        'font-family="JetBrains Mono, Consolas, monospace" font-size="21" letter-spacing="6" '
        f'font-weight="700">{_esc(_trunc(profile.basic.name.upper(), 28))} _</text>\n'
        "</svg>\n"
    )

    highlight_items = (skills[:3] if skills else [role, loc, f"@{user}"])[:3]
    highlight_labels = ("CURRENT FOCUS", "ACTIVE STACK", "IN THE QUEUE")
    cards: list[str] = []
    for idx, val in enumerate(highlight_items):
        cx = 20 + idx * 292
        cards.append(
            f'<rect x="{cx}" y="14" width="276" height="66" rx="10" fill="#121030" '
            f'stroke="{p.border}" stroke-opacity="0.6" />'
            f'<rect x="{cx}" y="26" width="4" height="42" rx="2" fill="{p.accent}" />'
            f'<text x="{cx + 16}" y="35" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="10" letter-spacing="1.8" font-weight="700">'
            f"{highlight_labels[idx]}</text>"
            f'<text x="{cx + 16}" y="60" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="15" font-weight="700">{_esc(_trunc(val, 24))}</text>'
        )
    highlights = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 94" width="100%" '
        f'role="img" aria-label="{name} highlights">\n'
        f'  <rect width="900" height="94" rx="12" fill="{p.bg_start}" '
        f'stroke="{p.border}" stroke-opacity="0.45" />\n'
        f"  {''.join(cards)}\n"
        "</svg>\n"
    )

    stack = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 78" width="100%" '
        f'role="img" aria-label="{name} production palette">\n'
        f'  <rect width="900" height="78" rx="12" fill="{p.bg_end}" stroke="{p.accent}" '
        'stroke-opacity="0.55" />\n'
        f'  <text x="28" y="22" fill="{p.subtitle}" font-family="{p.font_family}" '
        'font-size="10" letter-spacing="2" font-weight="700">PRODUCTION PALETTE</text>\n'
        f"  {skill_chips}\n"
        "</svg>\n"
    )

    proj_cards: list[str] = []
    for idx, pr in enumerate(profile.projects[:4]):
        px = 20 + idx * 218
        tag = _esc(_trunc(pr.technology_tags[0] if pr.technology_tags else "Open Source", 18))
        proj_cards.append(
            f'<rect x="{px}" y="14" width="204" height="78" rx="10" fill="#111633" '
            f'stroke="{p.border}" stroke-opacity="0.65" />'
            f'<text x="{px + 14}" y="34" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="10" font-weight="700">0{idx + 1}</text>'
            f'<text x="{px + 14}" y="56" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="14" font-weight="700">{_esc(_trunc(pr.name, 19))}</text>'
            f'<text x="{px + 14}" y="78" fill="{p.muted}" font-family="{p.font_family}" '
            f'font-size="11">{tag}</text>'
        )
    if not proj_cards:
        proj_cards.append(
            f'<text x="28" y="56" fill="{p.title}" font-family="{p.font_family}" '
            'font-size="15">Add projects in profile.yml to populate the reel</text>'
        )
    projects = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 106" width="100%" '
        f'role="img" aria-label="{name} featured reel">\n'
        f'  <rect width="900" height="106" rx="12" fill="{p.bg_start}" '
        f'stroke="{p.border}" stroke-opacity="0.5" />\n'
        f"  {''.join(proj_cards)}\n"
        "</svg>\n"
    )

    # Deterministic decorative contribution trail grid with animated snake pulse
    seed = sum(ord(c) for c in profile.basic.github_username)
    cell_shades = ("#161b2e", "#1e293b", "#2d2a6e", "#5b21b6", "#2dd4bf")
    grid_cells: list[str] = []
    for col in range(34):
        for row in range(4):
            shade = cell_shades[(seed + col * 3 + row * 7) % len(cell_shades)]
            gx = 310 + col * 16
            gy = 20 + row * 16
            grid_cells.append(
                f'<rect x="{gx}" y="{gy}" width="11" height="11" rx="2.5" fill="{shade}" />'
            )
    snake = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 100" width="100%" '
        f'role="img" aria-label="{name} contribution trail">\n'
        f'  <rect width="900" height="100" rx="12" fill="#090d1e" stroke="{p.border}" '
        'stroke-opacity="0.65" />\n'
        f'  <text x="28" y="38" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="11" letter-spacing="1.8" font-weight="700">CONTRIBUTION TRAIL · @{user}'
        "</text>\n"
        f'  <text x="28" y="66" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="15" font-weight="600">{len(profile.projects)} projects · '
        f"{len(_all_skills(profile))} skills</text>\n"
        f"  {''.join(grid_cells)}\n"
        '  <rect x="310" y="36" width="11" height="11" rx="2.5" fill="#2dd4bf">\n'
        '    <animate attributeName="x" values="310;838;310" dur="8s" repeatCount="indefinite" />\n'
        "  </rect>\n"
        "</svg>\n"
    )

    board_squares: list[str] = []
    for row in range(3):
        for col in range(8):
            fill = "#1e1b4b" if (row + col) % 2 == 0 else "#312e81"
            board_squares.append(
                f'<rect x="{24 + col * 18}" y="{14 + row * 18}" width="18" height="18" '
                f'fill="{fill}" />'
            )
    chess = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 82" width="100%" '
        f'role="img" aria-label="{name} chess replay">\n'
        f'  <rect width="900" height="82" rx="12" fill="{p.bg_end}" stroke="{p.border}" '
        'stroke-opacity="0.65" />\n'
        f"  {''.join(board_squares)}\n"
        '  <circle cx="87" cy="41" r="5.5" fill="#2dd4bf">\n'
        '    <animate attributeName="cx" values="87;123;87" dur="4s" repeatCount="indefinite" />\n'
        "  </circle>\n"
        f'  <text x="196" y="35" fill="{p.accent}" font-family="{p.font_family}" '
        'font-size="11" letter-spacing="2" font-weight="700">PLAY THE NEXT MOVE</text>\n'
        f'  <text x="196" y="58" fill="{p.title}" '
        'font-family="JetBrains Mono, Consolas, monospace" font-size="15">'
        f"1. e4 e5  2. Nf3 Nc6  3. Bb5 a6  ·  @{user}</text>\n"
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
    title = _esc(_trunc(project.name, 42))
    desc = _esc(_trunc(project.description, 94))
    tags = _esc(_trunc(" · ".join(project.technology_tags[:4]) or "Open Source", 64))
    badge = "FEATURED" if project.featured else "OPEN SOURCE"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 112" width="100%" '
        f'role="img" aria-label="{title}: {desc}">\n'
        f'  <rect x="1" y="1" width="898" height="110" rx="12" fill="{p.bg_start}" '
        f'stroke="{p.border}" stroke-width="1.5" />\n'
        f'  <rect x="16" y="16" width="5" height="80" rx="2.5" fill="{p.accent}" />\n'
        f'  <text x="36" y="36" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="12" letter-spacing="1.5" font-weight="700">CASE 0{index + 1}</text>\n'
        f'  <text x="112" y="36" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="21" font-weight="700">{title}</text>\n'
        '  <rect x="768" y="18" width="108" height="24" rx="12" fill="#ffedd5" '
        f'stroke="{p.border}" />\n'
        f'  <text x="822" y="34" text-anchor="middle" fill="{p.accent}" '
        f'font-family="{p.font_family}" font-size="10" font-weight="700">{badge}</text>\n'
        f'  <text x="36" y="66" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="14">{desc}</text>\n'
        f'  <text x="36" y="92" fill="{p.muted}" font-family="{p.font_family}" '
        f'font-size="12">{tags}</text>\n'
        "</svg>\n"
    )


def _render_magazine_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.MAGAZINE]
    name = _esc(_trunc(profile.basic.name, 32))
    user = _esc(profile.basic.github_username)
    role = _esc(_trunc(profile.basic.professional_title or "Editorial Profile", 52))
    bio = _esc(_trunc(profile.basic.bio or "", 74))
    initials = _esc(_initials(profile.basic.name))
    skills = _all_skills(profile)[:6]
    skill_chips = _skill_chips_svg(
        skills or ["Python"],
        x_start=28,
        y=44,
        bg="#ffedd5",
        border=p.border,
        fg=p.title,
        font=p.font_family,
        dot_color=p.accent,
    )

    svgs: dict[str, str] = {
        "assets/mag-cover.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 202" width="100%" '
            f'role="img" aria-label="{name}: {role}">\n'
            "  <defs>\n"
            '    <linearGradient id="mag-bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
            '      <stop offset="0%" stop-color="#fffdf8" />\n'
            '      <stop offset="100%" stop-color="#ffedd5" />\n'
            "    </linearGradient>\n"
            "  </defs>\n"
            f'  <rect width="900" height="202" rx="14" fill="url(#mag-bg)" '
            f'stroke="{p.border}" stroke-width="2" />\n'
            f'  <rect x="10" y="10" width="880" height="182" rx="10" fill="none" '
            f'stroke="{p.border}" stroke-opacity="0.28" />\n'
            f'  <line x1="36" y1="52" x2="864" y2="52" stroke="{p.border}" '
            'stroke-opacity="0.45" />\n'
            f'  <text x="36" y="36" fill="{p.accent}" font-family="{p.font_family}" '
            'font-size="12" letter-spacing="2.5" font-weight="700">'
            f"ISSUE NO. 01 · @{user.upper()}</text>\n"
            f'  <text x="864" y="36" text-anchor="end" fill="{p.muted}" '
            f'font-family="{p.font_family}" font-size="11" letter-spacing="1.8">'
            "PROFILEFORGE EDITION</text>\n"
            f'  <circle cx="816" cy="120" r="36" fill="#fffaf3" stroke="{p.border}" '
            'stroke-width="2" />\n'
            f'  <text x="816" y="128" text-anchor="middle" fill="{p.accent}" '
            f'font-family="{p.font_family}" font-size="22" font-weight="700">{initials}</text>\n'
            f'  <text x="36" y="106" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="40" font-weight="700">{name}</text>\n'
            f'  <text x="36" y="140" fill="{p.subtitle}" font-family="{p.font_family}" '
            f'font-size="18">{role}</text>\n'
            f'  <text x="36" y="170" fill="{p.muted}" font-family="{p.font_family}" '
            f'font-size="13">{bio}</text>\n'
            "</svg>\n"
        ),
        "assets/mag-shelf.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 56" width="100%" '
            f'role="img" aria-label="Things I built">\n'
            f'  <rect width="900" height="56" rx="10" fill="{p.bg_end}" stroke="{p.border}" />\n'
            f'  <circle cx="28" cy="28" r="5" fill="{p.accent}" />\n'
            f'  <text x="44" y="34" fill="{p.title}" font-family="{p.font_family}" '
            'font-size="20" font-weight="700">Things I built</text>\n'
            f'  <text x="872" y="33" text-anchor="end" fill="{p.muted}" '
            f'font-family="{p.font_family}" font-size="12">'
            f"{len(profile.projects)} selected works</text>\n"
            "</svg>\n"
        ),
        "assets/mag-langs.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 84" width="100%" '
            f'role="img" aria-label="Most used languages">\n'
            f'  <rect width="900" height="84" rx="12" fill="{p.bg_start}" stroke="{p.border}" />\n'
            f'  <text x="28" y="26" fill="{p.accent}" font-family="{p.font_family}" '
            'font-size="11" letter-spacing="2" font-weight="700">MOST USED STACK</text>\n'
            f"  {skill_chips}\n"
            "</svg>\n"
        ),
    }
    for idx, project in enumerate(profile.projects[:4]):
        svgs[f"assets/mag-case-{idx}.svg"] = _render_mag_case_svg(project, idx)
    return svgs


def _render_glass_neofetch_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.GLASS_NEOFETCH]
    name = _esc(_trunc(profile.basic.name, 34))
    user = _esc(profile.basic.github_username)
    role = _esc(_trunc(profile.basic.professional_title or "Developer", 44))
    loc = _esc(_trunc(profile.basic.location or "Remote", 34))
    langs = _esc(_trunc(", ".join(profile.skills.programming_languages[:5]) or "Python", 44))
    tools = _esc(
        _trunc(", ".join((profile.skills.frameworks + profile.skills.tools)[:5]) or "Git", 44)
    )
    swatches = "".join(
        f'<rect x="{710 + i * 24}" y="224" width="16" height="10" rx="2" fill="{c}" />'
        for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f", "#38bdf8", "#a78bfa", "#f472b6"))
    )

    card = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 264" width="100%" '
        f'role="img" aria-label="{name}: neofetch-style profile card">\n'
        "  <defs>\n"
        '    <linearGradient id="glass-bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#0b1120" />\n'
        '      <stop offset="100%" stop-color="#162238" />\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        f'  <rect width="900" height="264" rx="16" fill="url(#glass-bg)" stroke="{p.border}" '
        'stroke-width="1.5" />\n'
        '  <rect x="12" y="38" width="876" height="214" rx="12" fill="#0d1117" '
        'fill-opacity="0.72" stroke="#7dd3fc" stroke-opacity="0.22" />\n'
        '  <circle cx="28" cy="20" r="5.5" fill="#ff5f56" />\n'
        '  <circle cx="46" cy="20" r="5.5" fill="#ffbd2e" />\n'
        '  <circle cx="64" cy="20" r="5.5" fill="#27c93f" />\n'
        f'  <text x="450" y="24" text-anchor="middle" fill="{p.muted}" '
        f'font-family="{p.font_family}" font-size="12">{user}@github — neofetch</text>\n'
        '  <rect x="28" y="52" width="220" height="184" rx="10" fill="#131c2e" '
        f'stroke="{p.border}" stroke-opacity="0.45" />\n'
        f'  <text x="138" y="132" text-anchor="middle" fill="{p.accent}" '
        'font-family="JetBrains Mono, Consolas, monospace" font-size="42" font-weight="700">'
        "&gt;_</text>\n"
        '  <rect x="166" y="114" width="10" height="20" fill="#38bdf8">\n'
        '    <animate attributeName="opacity" values="1;0;1" '
        'dur="1.1s" repeatCount="indefinite" />\n'
        "  </rect>\n"
        f'  <text x="138" y="172" text-anchor="middle" fill="{p.title}" '
        f'font-family="JetBrains Mono, Consolas, monospace" font-size="14">@{user}</text>\n'
        f'  <text x="276" y="76" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="16" font-weight="700">{user}@github</text>\n'
        f'  <text x="276" y="98" fill="{p.muted}" font-family="{p.font_family}" '
        'font-size="13">------------------------------------------</text>\n'
        f'  <text x="276" y="122" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="14">Name:     {name}</text>\n'
        f'  <text x="276" y="146" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="14">Role:     {role}</text>\n'
        f'  <text x="276" y="170" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="14">Location: {loc}</text>\n'
        f'  <text x="276" y="194" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="14">Langs:    {langs}</text>\n'
        f'  <text x="276" y="218" fill="{p.muted}" font-family="{p.font_family}" '
        f'font-size="14">Tools:    {tools}</text>\n'
        f"  {swatches}\n"
        "</svg>\n"
    )
    return {"assets/glass-neofetch.svg": card}


def _render_neon_circuit_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.NEON_CIRCUIT]
    name = _esc(_trunc(profile.basic.name, 34))
    user = _esc(profile.basic.github_username)
    role = _esc(_trunc(profile.basic.professional_title or "Developer", 44))
    loc = _esc(_trunc(profile.basic.location or "Remote", 28))

    hero = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 198" width="100%" '
        f'role="img" aria-label="{name} profile banner">\n'
        "  <defs>\n"
        '    <linearGradient id="neon-bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#070b14" />\n'
        '      <stop offset="100%" stop-color="#140c36" />\n'
        "    </linearGradient>\n"
        '    <linearGradient id="neon-title" x1="0%" y1="0%" x2="100%" y2="0%">\n'
        '      <stop offset="0%" stop-color="#7df9ff" />\n'
        '      <stop offset="50%" stop-color="#00ffa3" />\n'
        '      <stop offset="100%" stop-color="#7b5cff" />\n'
        "    </linearGradient>\n"
        f"    {_svg_grid_defs('neon-grid', '#7b5cff', 30, 0.08)}\n"
        "  </defs>\n"
        f'  <rect width="900" height="198" rx="14" fill="url(#neon-bg)" stroke="{p.border}" '
        'stroke-width="2" />\n'
        '  <rect width="900" height="198" rx="14" fill="url(#neon-grid)" />\n'
        '  <path d="M24 34 H180 L212 62 H290 M876 164 H720 L688 136 H610" fill="none" '
        f'stroke="{p.accent}" stroke-width="2" stroke-dasharray="10 6">\n'
        '    <animate attributeName="stroke-dashoffset" values="0;32" dur="3s" '
        'repeatCount="indefinite" />\n'
        "  </path>\n"
        f'  <circle cx="290" cy="62" r="4.5" fill="{p.border}">\n'
        '    <animate attributeName="r" values="3.5;5.5;3.5" dur="2s" repeatCount="indefinite" />\n'
        "  </circle>\n"
        f'  <circle cx="610" cy="136" r="4.5" fill="{p.title}">\n'
        '    <animate attributeName="r" values="3.5;5.5;3.5" dur="2s" repeatCount="indefinite" />\n'
        "  </circle>\n"
        f'  <text x="450" y="42" text-anchor="middle" fill="{p.subtitle}" '
        f'font-family="{p.font_family}" font-size="11" letter-spacing="3">NODE · @{user}</text>\n'
        f'  <text x="450" y="98" text-anchor="middle" fill="url(#neon-title)" '
        f'font-family="{p.font_family}" font-size="38" font-weight="800">{name}</text>\n'
        f'  <text x="450" y="136" text-anchor="middle" fill="{p.subtitle}" '
        f'font-family="{p.font_family}" font-size="16">{role} · {loc}</text>\n'
        f'  <text x="450" y="168" text-anchor="middle" fill="{p.muted}" '
        f'font-family="{p.font_family}" font-size="12">'
        f"{len(profile.projects)} repositories · {len(_all_skills(profile))} stack nodes</text>\n"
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
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 82" width="100%" '
        f'role="img" aria-label="Contribution activity for @{user}">\n'
        f'  <rect width="900" height="82" rx="10" fill="{p.bg_end}" stroke="{p.accent}" />\n'
        f'  <text x="28" y="30" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="12" font-weight="700">NEON ACTIVITY MATRIX · @{user}</text>\n'
        f'  <text x="28" y="56" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="14">{len(profile.projects)} repositories · '
        f"{len(_all_skills(profile))} skills configured</text>\n"
        "</svg>\n"
    )
    return {
        "assets/neon-hero.svg": hero,
        "assets/neon-divider.svg": divider,
        "assets/neon-stats.svg": stats,
        "assets/neon-heatmap.svg": heatmap,
    }


def _render_case_project_svg(project: ProjectItem, index: int) -> str:
    p = THEME_PALETTES[ThemeName.CASE_STUDY]
    title = _esc(_trunc(project.name, 42))
    desc = _esc(_trunc(project.description, 94))
    tags = _esc(_trunc(" · ".join(project.technology_tags[:4]) or "Open Source", 64))
    badge = "FEATURED" if project.featured else "CASE STUDY"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 112" width="100%" '
        f'role="img" aria-label="{title}: {desc}">\n'
        f'  <rect x="1" y="1" width="898" height="110" rx="12" fill="{p.bg_start}" '
        f'stroke="{p.border}" stroke-width="1.5" />\n'
        f'  <rect x="16" y="16" width="5" height="80" rx="2.5" fill="{p.accent}" />\n'
        f'  <text x="36" y="36" fill="{p.accent}" font-family="{p.font_family}" '
        f'font-size="12" letter-spacing="1.5" font-weight="700">WORK 0{index + 1}</text>\n'
        f'  <text x="112" y="36" fill="{p.title}" font-family="{p.font_family}" '
        f'font-size="21" font-weight="700">{title}</text>\n'
        '  <rect x="768" y="18" width="108" height="24" rx="12" fill="#2e236c" '
        f'stroke="{p.border}" />\n'
        f'  <text x="822" y="34" text-anchor="middle" fill="{p.accent}" '
        f'font-family="{p.font_family}" font-size="10" font-weight="700">{badge}</text>\n'
        f'  <text x="36" y="66" fill="{p.subtitle}" font-family="{p.font_family}" '
        f'font-size="14">{desc}</text>\n'
        f'  <text x="36" y="92" fill="{p.muted}" font-family="{p.font_family}" '
        f'font-size="12">{tags}</text>\n'
        "</svg>\n"
    )


def _render_case_study_svgs(profile: ProfileConfig) -> dict[str, str]:
    p = THEME_PALETTES[ThemeName.CASE_STUDY]
    name = _esc(_trunc(profile.basic.name, 34))
    user = _esc(profile.basic.github_username)
    role = _esc(_trunc(profile.basic.professional_title or "Engineer", 44))
    loc = _esc(_trunc(profile.basic.location or "Remote", 28))
    initials = _esc(_initials(profile.basic.name))

    svgs: dict[str, str] = {
        "assets/case-hero.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 202" width="100%" '
            f'role="img" aria-label="{name} — {role}">\n'
            "  <defs>\n"
            '    <linearGradient id="case-bg" x1="0%" y1="0%" x2="100%" y2="100%">\n'
            '      <stop offset="0%" stop-color="#131132" />\n'
            '      <stop offset="100%" stop-color="#2c2169" />\n'
            "    </linearGradient>\n"
            "  </defs>\n"
            f'  <rect width="900" height="202" rx="14" fill="url(#case-bg)" '
            f'stroke="{p.border}" stroke-width="2" />\n'
            f'  <rect x="10" y="10" width="880" height="182" rx="10" fill="none" '
            f'stroke="{p.border}" stroke-opacity="0.3" />\n'
            f'  <circle cx="812" cy="101" r="38" fill="#1b1647" stroke="{p.border}" '
            'stroke-width="2" />\n'
            f'  <text x="812" y="110" text-anchor="middle" fill="{p.accent}" '
            f'font-family="{p.font_family}" font-size="24" font-weight="700">{initials}</text>\n'
            f'  <text x="40" y="52" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="12" letter-spacing="2.5" font-weight="700">'
            f"PORTFOLIO DOSSIER · @{user}</text>\n"
            f'  <text x="40" y="108" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="38" font-weight="700">{name}</text>\n'
            f'  <text x="40" y="144" fill="{p.subtitle}" font-family="{p.font_family}" '
            f'font-size="18">{role} · {loc}</text>\n'
            f'  <text x="40" y="172" fill="{p.muted}" font-family="{p.font_family}" '
            f'font-size="12">{len(profile.projects)} case studies · '
            f"{len(_all_skills(profile))} capabilities</text>\n"
            "</svg>\n"
        ),
        "assets/case-proof.svg": render_stats_card_svg(profile),
        "assets/case-commits.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 96" width="100%" '
            f'role="img" aria-label="{name} commit log">\n'
            f'  <rect width="900" height="96" rx="12" fill="{p.bg_end}" stroke="{p.border}" />\n'
            f'  <text x="32" y="42" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="18" font-weight="700">Commit Log · @{user}</text>\n'
            f'  <text x="32" y="70" fill="{p.subtitle}" font-family="{p.font_family}" '
            f'font-size="14">{len(profile.projects)} configured repositories · '
            "A year of building and shipping software.</text>\n"
            "</svg>\n"
        ),
        "assets/case-sign.svg": (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 76" width="100%" '
            f'role="img" aria-label="{name}">\n'
            f'  <rect width="900" height="76" rx="12" fill="{p.bg_start}" stroke="{p.border}" />\n'
            f'  <text x="450" y="46" text-anchor="middle" fill="{p.accent}" '
            f'font-family="{p.font_family}" font-size="22" font-weight="700">{name}</text>\n'
            "</svg>\n"
        ),
    }
    chapters = [
        ("01", "About", f"Hello, I'm {_trunc(profile.basic.name, 40)}."),
        ("02", "Selected work", "Products, not assignments."),
        ("03", "Toolkit", "The tools I reach for."),
        ("04", "Commit log", "A year of building."),
        ("05", "Connect", "Let's build something worth explaining."),
    ]
    for num, title, sub in chapters:
        svgs[f"assets/case-chapter-{num}.svg"] = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 80" width="100%" '
            f'role="img" aria-label="{num} {title} — {_esc(sub)}">\n'
            f'  <rect width="900" height="80" rx="12" fill="{p.bg_end}" stroke="{p.border}" />\n'
            f'  <text x="28" y="50" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="28" font-weight="700">{num}</text>\n'
            f'  <text x="84" y="34" fill="{p.accent}" font-family="{p.font_family}" '
            f'font-size="12" letter-spacing="2" font-weight="700">{_esc(title.upper())}</text>\n'
            f'  <text x="84" y="60" fill="{p.title}" font-family="{p.font_family}" '
            f'font-size="17">{_esc(sub)}</text>\n'
            "</svg>\n"
        )
    for idx, project in enumerate(profile.projects[:4], start=1):
        svgs[f"assets/case-project-{idx}.svg"] = _render_case_project_svg(project, idx - 1)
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

    generated["banner"] = Path("assets/profile-banner.svg")
    if "assets/github-stats.svg" in svg_map:
        generated["github_stats"] = Path("assets/github-stats.svg")

    return generated
