"""Typer CLI entrypoint (`profileforge`) for profile-readme-builder."""

from pathlib import Path
from typing import Annotated

import typer

from profile_readme_builder.exceptions import ProfileConfigError
from profile_readme_builder.export import export_profile_zip
from profile_readme_builder.loader import load_profile
from profile_readme_builder.models import ThemeName
from profile_readme_builder.models.base import normalize_theme_value
from profile_readme_builder.rendering import generate_profile, render_readme

app = typer.Typer(
    name="profileforge",
    help="Generate, preview, and export GitHub profile READMEs from YAML.",
    no_args_is_help=True,
)

_MINIMAL_TEMPLATE = """basic:
  name: "Example Developer"
  github_username: "example-developer"
  professional_title: "Software Engineer"
  bio: "Building open-source developer tools."

display:
  theme: "dark-professional"
"""


def _resolve_theme(theme: str | None) -> ThemeName | None:
    """Parse an optional CLI theme string into ThemeName or exit with code 2."""
    if theme is None:
        return None
    normalized = normalize_theme_value(theme)
    try:
        return ThemeName(normalized)
    except ValueError:
        valid = ", ".join(t.value for t in ThemeName)
        typer.secho(
            f"Invalid theme '{theme}'. Choose one of: {valid}",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(code=2) from None


def _load_or_exit(config: Path):
    """Load profile configuration or print a clean error and exit 1."""
    try:
        return load_profile(config)
    except ProfileConfigError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from None


@app.command()
def init(
    output: Annotated[
        Path,
        typer.Option("--output", "-o", help="Destination path for the new profile YAML file."),
    ] = Path("profile.yml"),
    force: Annotated[
        bool,
        typer.Option("--force", "-f", help="Overwrite the destination file if it already exists."),
    ] = False,
) -> None:
    """Create a local profile configuration from profile.example.yml."""
    if output.exists() and not force:
        typer.secho(
            f"Refusing to overwrite existing '{output}'. Pass --force to overwrite.",
            fg=typer.colors.RED,
            err=True,
        )
        raise typer.Exit(code=1)

    example_path = Path("profile.example.yml")
    content = (
        example_path.read_text(encoding="utf-8") if example_path.is_file() else _MINIMAL_TEMPLATE
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")
    typer.secho(f"Created profile configuration at '{output}'.", fg=typer.colors.GREEN)


@app.command()
def validate(
    config: Annotated[
        Path,
        typer.Option("--config", "-c", help="Path to the profile YAML file."),
    ] = Path("profile.yml"),
) -> None:
    """Validate a profile YAML configuration file."""
    profile = _load_or_exit(config)
    typer.secho(
        f"Valid profile configuration '{config}' "
        f"(user={profile.basic.github_username}, theme={profile.display.theme.value}).",
        fg=typer.colors.GREEN,
    )


@app.command()
def generate(
    config: Annotated[
        Path,
        typer.Option("--config", "-c", help="Path to the profile YAML file."),
    ] = Path("profile.yml"),
    output_dir: Annotated[
        Path,
        typer.Option("--output-dir", "-o", help="Directory for generated README.md and assets/."),
    ] = Path("output"),
    theme: Annotated[
        str | None,
        typer.Option("--theme", "-t", help="Override the configured theme."),
    ] = None,
) -> None:
    """Generate README.md and required SVG assets."""
    profile = _load_or_exit(config)
    theme_override = _resolve_theme(theme)
    result = generate_profile(profile, output_dir, theme_override=theme_override)
    typer.secho(
        f"Generated '{result.readme_path}' and {len(result.asset_paths)} SVG asset(s).",
        fg=typer.colors.GREEN,
    )


@app.command()
def preview(
    config: Annotated[
        Path,
        typer.Option("--config", "-c", help="Path to the profile YAML file."),
    ] = Path("profile.yml"),
    theme: Annotated[
        str | None,
        typer.Option("--theme", "-t", help="Preview using a specific theme."),
    ] = None,
) -> None:
    """Print a local Markdown preview of the generated README."""
    profile = _load_or_exit(config)
    theme_override = _resolve_theme(theme)
    rendered = render_readme(profile, theme_override=theme_override)
    typer.echo(rendered)


@app.command()
def export(
    config: Annotated[
        Path,
        typer.Option("--config", "-c", help="Path to the profile YAML file."),
    ] = Path("profile.yml"),
    output: Annotated[
        Path,
        typer.Option("--output", "-o", help="Destination ZIP archive path."),
    ] = Path("output/profile-readme.zip"),
    theme: Annotated[
        str | None,
        typer.Option("--theme", "-t", help="Override the configured theme."),
    ] = None,
) -> None:
    """Export generated README.md and SVG assets as a ZIP archive."""
    profile = _load_or_exit(config)
    theme_override = _resolve_theme(theme)
    zip_path = export_profile_zip(profile, output, theme_override=theme_override)
    typer.secho(f"Exported profile archive to '{zip_path}'.", fg=typer.colors.GREEN)


@app.command()
def studio(
    host: Annotated[
        str,
        typer.Option("--host", help="Host interface to bind (defaults to localhost)."),
    ] = "127.0.0.1",
    port: Annotated[
        int,
        typer.Option("--port", "-p", help="Port for the Local Preview Studio server."),
    ] = 8000,
    config: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Optional path to profile.yml inside workspace."),
    ] = None,
) -> None:
    """Launch the local web-based Preview Studio."""
    import uvicorn

    from profile_readme_builder.api import create_app

    try:
        studio_app = create_app(workspace_dir=Path.cwd(), config_path=config)
    except PermissionError as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from None

    typer.secho(
        f"Starting Local Preview Studio at http://{host}:{port}",
        fg=typer.colors.GREEN,
    )
    uvicorn.run(studio_app, host=host, port=port, log_level="info")
