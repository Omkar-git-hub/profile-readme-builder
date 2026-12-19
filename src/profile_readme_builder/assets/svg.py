"""Safe, theme-aware SVG asset generator for GitHub profile READMEs."""

from dataclasses import dataclass
from html import escape
from pathlib import Path

from profile_readme_builder.models import ProfileConfig, ThemeName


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
    ThemeName.DARK_PROFESSIONAL: ThemePalette(
        bg_start="#0d1117",
        bg_end="#161b22",
        border="#30363d",
        title="#f0f6fc",
        subtitle="#8b949e",
        accent="#58a6ff",
        muted="#8b949e",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.LIGHT_PROFESSIONAL: ThemePalette(
        bg_start="#ffffff",
        bg_end="#f6f8fa",
        border="#d0d7de",
        title="#1f2328",
        subtitle="#57606a",
        accent="#0969da",
        muted="#6e7781",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.TERMINAL: ThemePalette(
        bg_start="#0a0f0a",
        bg_end="#111a11",
        border="#2ea043",
        title="#3fb950",
        subtitle="#7ee787",
        accent="#56d364",
        muted="#6e9a75",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.NEON: ThemePalette(
        bg_start="#0f0720",
        bg_end="#1a0b3b",
        border="#ff2a85",
        title="#00f5d4",
        subtitle="#f72585",
        accent="#7209b7",
        muted="#b8c0ff",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.MINIMAL: ThemePalette(
        bg_start="#fafafa",
        bg_end="#fafafa",
        border="#e5e7eb",
        title="#111827",
        subtitle="#4b5563",
        accent="#111827",
        muted="#6b7280",
        font_family="Inter, Segoe UI, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.RECRUITER_READY: ThemePalette(
        bg_start="#f8fafc",
        bg_end="#eef2ff",
        border="#c7d2fe",
        title="#0f172a",
        subtitle="#334155",
        accent="#2563eb",
        muted="#475569",
        font_family="Segoe UI, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.DEVELOPER_PORTFOLIO: ThemePalette(
        bg_start="#0f172a",
        bg_end="#1e293b",
        border="#38bdf8",
        title="#f8fafc",
        subtitle="#cbd5e1",
        accent="#38bdf8",
        muted="#94a3b8",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.CREATIVE_PORTFOLIO: ThemePalette(
        bg_start="#fdf2f8",
        bg_end="#fae8ff",
        border="#f472b6",
        title="#831843",
        subtitle="#9d174d",
        accent="#db2777",
        muted="#be185d",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.CREATIVE_DEVELOPER: ThemePalette(
        bg_start="#111827",
        bg_end="#1f2937",
        border="#a78bfa",
        title="#f9fafb",
        subtitle="#ddd6fe",
        accent="#8b5cf6",
        muted="#9ca3af",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.EXECUTIVE_PROFILE: ThemePalette(
        bg_start="#0b132b",
        bg_end="#1c2541",
        border="#d4af37",
        title="#ffffff",
        subtitle="#e2e8f0",
        accent="#d4af37",
        muted="#94a3b8",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.FOUNDER: ThemePalette(
        bg_start="#18181b",
        bg_end="#27272a",
        border="#f97316",
        title="#fafafa",
        subtitle="#fdba74",
        accent="#f97316",
        muted="#a1a1aa",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.STUDENT: ThemePalette(
        bg_start="#ecfdf5",
        bg_end="#d1fae5",
        border="#34d399",
        title="#064e3b",
        subtitle="#047857",
        accent="#059669",
        muted="#065f46",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.RESUME_README: ThemePalette(
        bg_start="#ffffff",
        bg_end="#f1f5f9",
        border="#94a3b8",
        title="#0f172a",
        subtitle="#334155",
        accent="#0f172a",
        muted="#64748b",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.CASE_STUDY: ThemePalette(
        bg_start="#fefce8",
        bg_end="#fef9c3",
        border="#eab308",
        title="#713f12",
        subtitle="#854d0e",
        accent="#ca8a04",
        muted="#a16207",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.CASE_FILE: ThemePalette(
        bg_start="#1c1917",
        bg_end="#292524",
        border="#f59e0b",
        title="#fef3c7",
        subtitle="#fde68a",
        accent="#f59e0b",
        muted="#a8a29e",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.FRONT_PAGE: ThemePalette(
        bg_start="#fafaf9",
        bg_end="#f5f5f4",
        border="#1c1917",
        title="#0c0a09",
        subtitle="#44403c",
        accent="#b91c1c",
        muted="#57534e",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.EVERYTHING_HUB: ThemePalette(
        bg_start="#090d16",
        bg_end="#111827",
        border="#06b6d4",
        title="#ecfeff",
        subtitle="#a5f3fc",
        accent="#06b6d4",
        muted="#94a3b8",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.EDITORIAL_CARD: ThemePalette(
        bg_start="#ffffff",
        bg_end="#f8fafc",
        border="#cbd5e1",
        title="#1e293b",
        subtitle="#475569",
        accent="#6366f1",
        muted="#64748b",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.EDITORIAL_MAGAZINE: ThemePalette(
        bg_start="#18181b",
        bg_end="#09090b",
        border="#e4e4e7",
        title="#fafafa",
        subtitle="#d4d4d8",
        accent="#f43f5e",
        muted="#a1a1aa",
        font_family="Georgia, Cambria, Times New Roman, serif",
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
    ThemeName.MONOSPACE_CV: ThemePalette(
        bg_start="#111827",
        bg_end="#111827",
        border="#6b7280",
        title="#f9fafb",
        subtitle="#d1d5db",
        accent="#9ca3af",
        muted="#6b7280",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.ENGINEER: ThemePalette(
        bg_start="#0f172a",
        bg_end="#1e293b",
        border="#475569",
        title="#f8fafc",
        subtitle="#cbd5e1",
        accent="#60a5fa",
        muted="#94a3b8",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.FRONTEND_DEVELOPER: ThemePalette(
        bg_start="#eff6ff",
        bg_end="#dbeafe",
        border="#3b82f6",
        title="#1e3a8a",
        subtitle="#1d4ed8",
        accent="#2563eb",
        muted="#3b82f6",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.BACKEND_DEVELOPER: ThemePalette(
        bg_start="#090d16",
        bg_end="#131c2e",
        border="#10b981",
        title="#ecfdf5",
        subtitle="#6ee7b7",
        accent="#10b981",
        muted="#94a3b8",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.DEVOPS_ENGINEER: ThemePalette(
        bg_start="#0c1222",
        bg_end="#162032",
        border="#f59e0b",
        title="#fffbeb",
        subtitle="#fde68a",
        accent="#f59e0b",
        muted="#94a3b8",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.DATA_LAB: ThemePalette(
        bg_start="#0f172a",
        bg_end="#1e1b4b",
        border="#818cf8",
        title="#eef2ff",
        subtitle="#c7d2fe",
        accent="#6366f1",
        muted="#94a3b8",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.AI_ENGINEER: ThemePalette(
        bg_start="#0b0f19",
        bg_end="#1a103c",
        border="#c084fc",
        title="#faf5ff",
        subtitle="#e9d5ff",
        accent="#a855f7",
        muted="#a1a1aa",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.COMPETITIVE_PROGRAMMER: ThemePalette(
        bg_start="#0f172a",
        bg_end="#020617",
        border="#f43f5e",
        title="#fff1f2",
        subtitle="#fda4af",
        accent="#f43f5e",
        muted="#94a3b8",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.OPEN_SOURCE_MAINTAINER: ThemePalette(
        bg_start="#0d1117",
        bg_end="#161b22",
        border="#238636",
        title="#f0f6fc",
        subtitle="#7ee787",
        accent="#2ea043",
        muted="#8b949e",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.OSS_BUILDER: ThemePalette(
        bg_start="#0f172a",
        bg_end="#064e3b",
        border="#10b981",
        title="#ecfdf5",
        subtitle="#a7f3d0",
        accent="#34d399",
        muted="#6ee7b7",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.OPEN_SOURCE_PROOF: ThemePalette(
        bg_start="#f8fafc",
        bg_end="#e2e8f0",
        border="#0f766e",
        title="#0f172a",
        subtitle="#0f766e",
        accent="#0d9488",
        muted="#475569",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.PROJECT_SHOWCASE: ThemePalette(
        bg_start="#111827",
        bg_end="#1e1b4b",
        border="#ec4899",
        title="#fdf2f8",
        subtitle="#fbcfe8",
        accent="#ec4899",
        muted="#9ca3af",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.PROJECT_MAP: ThemePalette(
        bg_start="#0f172a",
        bg_end="#0c4a6e",
        border="#38bdf8",
        title="#f0f9ff",
        subtitle="#bae6fd",
        accent="#0284c7",
        muted="#7dd3fc",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.BLUEPRINT_CAD: ThemePalette(
        bg_start="#0a2463",
        bg_end="#1e3a8a",
        border="#93c5fd",
        title="#eff6ff",
        subtitle="#bfdbfe",
        accent="#60a5fa",
        muted="#93c5fd",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.PLAIN_TERMINAL: ThemePalette(
        bg_start="#000000",
        bg_end="#0a0a0a",
        border="#525252",
        title="#e5e5e5",
        subtitle="#a3a3a3",
        accent="#22c55e",
        muted="#737373",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.HACKER_TERMINAL: ThemePalette(
        bg_start="#020602",
        bg_end="#071a07",
        border="#00ff41",
        title="#00ff41",
        subtitle="#80ff9f",
        accent="#00ff41",
        muted="#22c55e",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.RETRO_GAMER: ThemePalette(
        bg_start="#1e1b4b",
        bg_end="#312e81",
        border="#facc15",
        title="#fef08a",
        subtitle="#fda4af",
        accent="#f43f5e",
        muted="#c4b5fd",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.ARCADE_CABINET: ThemePalette(
        bg_start="#090d16",
        bg_end="#1f1235",
        border="#ff007f",
        title="#00f5d4",
        subtitle="#ffbe0b",
        accent="#ff007f",
        muted="#a5b4fc",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.GAME_NIGHT: ThemePalette(
        bg_start="#1e1b2e",
        bg_end="#2d2640",
        border="#a78bfa",
        title="#f5f3ff",
        subtitle="#ddd6fe",
        accent="#f472b6",
        muted="#c4b5fd",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.PIXEL_RPG_HUD: ThemePalette(
        bg_start="#1a1c2c",
        bg_end="#29366f",
        border="#ffcd75",
        title="#f4f4f4",
        subtitle="#a7f070",
        accent="#ef7d57",
        muted="#94b0c2",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.MINECRAFT: ThemePalette(
        bg_start="#3b2f2f",
        bg_end="#1f3b1f",
        border="#5cb85c",
        title="#ffffff",
        subtitle="#a3e635",
        accent="#4ade80",
        muted="#d6d3d1",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.MARIO: ThemePalette(
        bg_start="#1d4ed8",
        bg_end="#1e40af",
        border="#facc15",
        title="#ffffff",
        subtitle="#fef08a",
        accent="#ef4444",
        muted="#dbeafe",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.VALORANT: ThemePalette(
        bg_start="#0f1923",
        bg_end="#1f2731",
        border="#ff4655",
        title="#ece8e1",
        subtitle="#ff4655",
        accent="#ff4655",
        muted="#768079",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.BATMAN: ThemePalette(
        bg_start="#09090b",
        bg_end="#18181b",
        border="#eab308",
        title="#fef08a",
        subtitle="#facc15",
        accent="#eab308",
        muted="#a1a1aa",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.STAR_WARS: ThemePalette(
        bg_start="#000000",
        bg_end="#090d16",
        border="#ffe81f",
        title="#ffe81f",
        subtitle="#93c5fd",
        accent="#ffe81f",
        muted="#9ca3af",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.GAME_MODE: ThemePalette(
        bg_start="#0f172a",
        bg_end="#1e293b",
        border="#22d3ee",
        title="#f8fafc",
        subtitle="#67e8f9",
        accent="#22d3ee",
        muted="#94a3b8",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.SNAKE_TRAIL: ThemePalette(
        bg_start="#0d1117",
        bg_end="#0b1f14",
        border="#39d353",
        title="#f0f6fc",
        subtitle="#56d364",
        accent="#39d353",
        muted="#8b949e",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.SNAKE_EAT_GRAPH: ThemePalette(
        bg_start="#090d16",
        bg_end="#064e3b",
        border="#4ade80",
        title="#ecfdf5",
        subtitle="#86efac",
        accent="#22c55e",
        muted="#6ee7b7",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.PAC_MAN_GRAPH: ThemePalette(
        bg_start="#090d16",
        bg_end="#1e1b4b",
        border="#2563eb",
        title="#facc15",
        subtitle="#93c5fd",
        accent="#facc15",
        muted="#60a5fa",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.CHESS_REPLAY: ThemePalette(
        bg_start="#1c1917",
        bg_end="#292524",
        border="#d6d3d1",
        title="#fafaf9",
        subtitle="#e7e5e4",
        accent="#a8a29e",
        muted="#78716c",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.CODE_PET: ThemePalette(
        bg_start="#0f172a",
        bg_end="#1e293b",
        border="#38bdf8",
        title="#f0f9ff",
        subtitle="#bae6fd",
        accent="#38bdf8",
        muted="#94a3b8",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.ACHIEVEMENT_SHELF: ThemePalette(
        bg_start="#1e1b4b",
        bg_end="#312e81",
        border="#fbbf24",
        title="#fef3c7",
        subtitle="#fde68a",
        accent="#f59e0b",
        muted="#c4b5fd",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.CHARACTER_SHEET: ThemePalette(
        bg_start="#1c1917",
        bg_end="#44403c",
        border="#d97706",
        title="#fef3c7",
        subtitle="#fcd34d",
        accent="#f59e0b",
        muted="#d6d3d1",
        font_family="Georgia, Cambria, Times New Roman, serif",
    ),
    ThemeName.PLAYABLE_SIGNAL: ThemePalette(
        bg_start="#020617",
        bg_end="#0f172a",
        border="#10b981",
        title="#ecfdf5",
        subtitle="#34d399",
        accent="#10b981",
        muted="#94a3b8",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
    ThemeName.AQUARIUM: ThemePalette(
        bg_start="#082f49",
        bg_end="#0c4a6e",
        border="#38bdf8",
        title="#f0f9ff",
        subtitle="#7dd3fc",
        accent="#0ea5e9",
        muted="#bae6fd",
        font_family="Segoe UI, Ubuntu, Helvetica Neue, Arial, sans-serif",
    ),
    ThemeName.CYBER_BLUE: ThemePalette(
        bg_start="#020617",
        bg_end="#0f172a",
        border="#00d8ff",
        title="#e0f2fe",
        subtitle="#38bdf8",
        accent="#00d8ff",
        muted="#7dd3fc",
        font_family="Consolas, Liberation Mono, Menlo, monospace",
    ),
}


def _esc(value: str) -> str:
    """Escape text for safe XML/SVG embedding."""
    return escape(value, quote=True)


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
    """Render a local GitHub stats configuration summary SVG card (no fabricated metrics)."""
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


def generate_svg_assets(profile: ProfileConfig, output_dir: Path) -> dict[str, Path]:
    """Generate required SVG assets under output_dir/assets and return relative paths."""
    assets_dir = output_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    generated: dict[str, Path] = {}

    banner_path = assets_dir / "profile-banner.svg"
    banner_path.write_text(render_header_banner_svg(profile), encoding="utf-8")
    generated["banner"] = Path("assets/profile-banner.svg")

    if profile.display.is_section_visible("github_stats") and profile.display.github_stats.enabled:
        stats_path = assets_dir / "github-stats.svg"
        stats_path.write_text(render_stats_card_svg(profile), encoding="utf-8")
        generated["github_stats"] = Path("assets/github-stats.svg")

    return generated
