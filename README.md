# Profile README Builder

A local-first, forkable, open-source GitHub Profile README Builder configured through a single YAML file.

> **Project Status — Phase 1 Complete (Foundation, Configuration & Validation)**
> Phase 1 establishes the Python package structure, Pydantic configuration models, safe YAML loading, field-specific validation, example configuration, tests, and CI quality gates. The README generation engine, `profileforge` CLI, local preview studio, and optional GitHub API integration will be added in Phases 2–4.

## Features (Phase 1)

- **Single YAML source of truth** (`profile.yml`, modelled after `profile.example.yml`)
- **Safe YAML parsing** using `yaml.safe_load`
- **Strict Pydantic v2 models** covering:
  - Basic information (`name`, `github_username`, `professional_title`, `bio`, `location`, `avatar_url`, `introduction`)
  - About section (`heading`, `description`, `custom_content`)
  - Categorized skills (`programming_languages`, `frameworks`, `libraries`, `tools`, `platforms`, `databases`, `technologies`)
  - Projects (`name`, `description`, `repository_url`, `demo_url`, `technology_tags`, `featured`)
  - Experience & Education entries with date consistency checks
  - Social links (`github`, `linkedin`, `portfolio`, `personal_website`, `custom_links`)
  - Display settings (`theme`, `section_visibility`, `section_ordering`, `github_stats`, `custom_sections`)
- **Field-specific validation errors** with dotted paths (e.g., `projects[0].repository_url`)
- **Security-first defaults**: HTTP(S)-only URL validation, GitHub username validation, and rejection of unknown fields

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

## Validating a Profile Configuration

Copy `profile.example.yml` to `profile.yml` (gitignored by default) and edit it with your details, then validate it:

```bash
python -m profile_readme_builder profile.example.yml
```

See [docs/configuration.md](docs/configuration.md) for the full Phase 1 configuration schema.

## Development & Quality Checks

Run the test suite and Ruff checks:

```bash
pytest
ruff check .
ruff format --check .
```

## Roadmap

1. **Phase 1 — Foundation, Configuration & Validation** *(Current)*
2. **Phase 2 — Generation Engine, Five Themes & `profileforge` CLI** *(Planned)*
3. **Phase 3 — Local Preview Studio (FastAPI + Vanilla JS)** *(Planned)*
4. **Phase 4 — Optional GitHub Integration, Actions & Release** *(Planned)*

## License

MIT License — see [LICENSE](LICENSE).
