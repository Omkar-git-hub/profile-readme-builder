# Contributing to Profile README Builder

Thank you for contributing!

## Development Setup

```bash
git clone https://github.com/Omkar-git-hub/profile-readme-builder.git
cd profile-readme-builder
python -m venv .venv
.venv\Scripts\Activate.ps1  # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

## Quality Checks

Run before opening a PR:

```bash
pytest -v
ruff check .
ruff format --check .
python -m compileall -q src tests
```

## Pull Request Guidelines

- Target `develop` (or the active phase branch).
- Use Conventional Commit messages (`feat:`, `fix:`, `docs:`, `test:`, `ci:`, `chore:`).
- Keep PRs focused and include tests for new behavior.
