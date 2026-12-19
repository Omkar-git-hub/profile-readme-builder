# Changelog

## [0.1.0] — Phase 1–4 Release Candidate

### Added
- **Phase 1:** Python 3.12+ package, Pydantic v2 `ProfileConfig` models, safe YAML loader, field-specific `ProfileValidationError`, `profile.example.yml`, CI quality gates.
- **Phase 2:** Jinja2 README rendering engine, 5 themes (`dark-professional`, `light-professional`, `terminal`, `neon`, `minimal`), XML-escaped SVG assets, safe ZIP exporter, `profileforge` CLI (`init`, `validate`, `generate`, `preview`, `export`).
- **Phase 3:** FastAPI + Vanilla JS Local Preview Studio (`profileforge studio`) with workspace confinement, live preview, section management, and ZIP download.
- **Phase 4:** Optional public GitHub API client (`GitHubClient`) with caching and rate-limit handling, safe local profile-repo staging (`stage_publish_files`), optional manual/scheduled GitHub Actions workflows, and open-source governance docs.
