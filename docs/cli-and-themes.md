# CLI, Themes, SVG Assets & ZIP Export (Phase 2)

## Themes

Set `display.theme` in `profile.yml` or pass `--theme <name>` to `profileforge generate`, `preview`, or `export`:

- `dark-professional` — Centered dark banner SVG, clean structured tables and dividers.
- `light-professional` — Crisp light banner SVG with editorial blockquote header.
- `terminal` — CLI/monospace aesthetic with `$ whoami` block and `## >_` headings.
- `neon` — High-contrast cyberpunk palette with `## ◈` headings.
- `minimal` — Distraction-free, typography-first Markdown.

Switching themes never modifies or erases your `profile.yml` data.

## `profileforge` Commands

| Command | Description | Key Options |
| --- | --- | --- |
| `profileforge init` | Create `profile.yml` from `profile.example.yml` | `--output`, `--force` |
| `profileforge validate` | Validate YAML configuration | `--config` |
| `profileforge generate` | Generate `README.md` and `assets/*.svg` | `--config`, `--output-dir`, `--theme` |
| `profileforge preview` | Print rendered Markdown to stdout | `--config`, `--theme` |
| `profileforge export` | Package `README.md` and SVGs into a ZIP | `--config`, `--output`, `--theme` |

## SVG Assets & ZIP Export

- `generate` writes `assets/profile-banner.svg` and (when `display.github_stats.enabled` and `github_stats` is visible) `assets/github-stats.svg`.
- All user-controlled text in SVGs is XML-escaped; no `<script>` tags or external image hosts are used.
- `export` packages `README.md`, `EXPORT_INSTRUCTIONS.md`, and `assets/*.svg` using relative POSIX paths and blocks path traversal.

## Troubleshooting

- **`Refusing to overwrite existing 'profile.yml'`**: Pass `--force` to `profileforge init` if you intentionally want to replace it.
- **`Invalid theme '...'`**: Use one of `dark-professional`, `light-professional`, `terminal`, `neon`, `minimal`.
- **Validation errors**: Run `profileforge validate --config <path>` to see dotted field paths and exact reasons.
