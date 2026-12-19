# Local Preview Studio (Phase 3)

The Local Preview Studio provides a browser-based interface for editing `profile.yml`, switching between all five themes, toggling and reordering sections, validating YAML, generating `README.md` + SVG assets, and downloading a ZIP archive.

> **Note:** GitHub displays your generated `README.md` and SVG assets statically. The Local Preview Studio is a local editing and preview tool — theme switching happens locally before you export and publish.

## Starting the Studio

```bash
profileforge studio
```

By default, the server binds to `127.0.0.1:8000`. Open http://127.0.0.1:8000 in your browser.

Options:
- `--host` (default `127.0.0.1`): Host interface to bind.
- `--port`, `-p` (default `8000`): Port number.
- `--config`, `-c`: Optional path to a `profile.yml` inside the workspace.

## Features

- **Profile Editor:** Edit basic info, about section, categorized skills, and social links with live preview updates.
- **Theme Selector:** Switch between `dark-professional`, `light-professional`, `terminal`, `neon`, and `minimal` without losing unsaved edits.
- **Section Management:** Enable/disable sections and reorder them with `↑` / `↓` controls.
- **YAML Editor & Validation:** Edit raw YAML, validate with field-specific errors, and save back to `profile.yml` (with unsaved-changes warning).
- **Generate & Export ZIP:** Generate `README.md` and `assets/*.svg` into `output/`, or download `profile-readme.zip` directly from the browser.

## Security & Workspace Restrictions

- Binds to `127.0.0.1` (localhost) by default.
- File reads and writes are strictly confined to the configured workspace directory; path traversal (`..`) or outside paths are rejected.
- No arbitrary filesystem access, no secret exposure, and no remote GitHub publishing.

## Troubleshooting

- **Port already in use:** Run `profileforge studio --port 8080`.
- **Save failed:** Click **Validate** or check the **YAML** tab for field-specific validation errors.
- **Path outside workspace error:** Ensure `--config` points to a file inside the current working directory.
