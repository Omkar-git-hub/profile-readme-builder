# Profile README Builder

A local-first, forkable, open-source GitHub Profile README Builder configured through a single YAML file.

> **Project Status — Phase 2 Complete (Generation Engine, Five Themes & `profileforge` CLI)**
> Phase 2 adds the Jinja2 README rendering engine, five themes (`dark-professional`, `light-professional`, `terminal`, `neon`, `minimal`), theme-aware SVG asset generation, safe ZIP export, and the `profileforge` CLI. The local browser preview studio and optional GitHub API integration will be added in Phases 3–4.

## Features

- **Single YAML source of truth** (`profile.yml`, modelled after `profile.example.yml`)
- **Safe YAML parsing & strict Pydantic v2 validation** with field-specific errors
- **Five selectable themes**: `dark-professional`, `light-professional`, `terminal`, `neon`, `minimal`
- **Theme-aware SVG assets** (`assets/profile-banner.svg`, `assets/github-stats.svg`) with XML escaping
- **ZIP export** (`README.md`, `assets/*.svg`, `EXPORT_INSTRUCTIONS.md`) with path traversal protection
- **`profileforge` CLI**: `init`, `validate`, `generate`, `preview`, `export`

## Installation

Requires **Python 3.12+**.

```bash
git clone https://github.com/Omkar-git-hub/profile-readme-builder.git
cd profile-readme-builder
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **Linux / macOS:** `source .venv/bin/activate`

Install the package with development dependencies:

```bash
pip install -e ".[dev]"
```

## Quick Start (`profileforge` CLI)

1. Initialize your local `profile.yml` from `profile.example.yml`:

   ```bash
   profileforge init
   ```

2. Validate your configuration:

   ```bash
   profileforge validate --config profile.yml
   ```

   *(Phase 1 module validation also remains available: `python -m profile_readme_builder profile.example.yml`.)*

3. Preview Markdown locally in your terminal (optionally override theme):

   ```bash
   profileforge preview --config profile.example.yml --theme terminal
   ```

4. Generate `README.md` and SVG assets into `output/`:

   ```bash
   profileforge generate --config profile.example.yml --output-dir output
   ```

5. Export a ready-to-publish ZIP archive:

   ```bash
   profileforge export --config profile.example.yml --output output/profile-readme.zip
   ```

See [docs/configuration.md](docs/configuration.md) for the YAML schema and [docs/cli-and-themes.md](docs/cli-and-themes.md) for themes, SVG assets, ZIP export, and troubleshooting.

## Development & Quality Checks

```bash
pytest
ruff check .
ruff format --check .
```

## Roadmap

1. **Phase 1 — Foundation, Configuration & Validation** *(Complete)*
2. **Phase 2 — Generation Engine, Five Themes & `profileforge` CLI** *(Complete)*
3. **Phase 3 — Local Preview Studio (FastAPI + Vanilla JS)** *(Planned)*
4. **Phase 4 — Optional GitHub Integration, Actions & Release** *(Planned)*

## License

MIT License — see [LICENSE](LICENSE).
