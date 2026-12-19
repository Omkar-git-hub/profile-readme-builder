"""FastAPI application factory and API routes for the Local Preview Studio."""

import tempfile
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from profile_readme_builder import __version__
from profile_readme_builder.api.schemas import (
    GenerateResponse,
    OrderingPayload,
    PreviewResponse,
    ProfilePayload,
    ThemePayload,
    ValidationErrorItem,
    ValidationResponse,
    VisibilityPayload,
    YamlPayload,
)
from profile_readme_builder.api.workspace import StudioWorkspace
from profile_readme_builder.assets import (
    generate_theme_svgs,
    render_header_banner_svg,
    render_stats_card_svg,
)
from profile_readme_builder.exceptions import ProfileLoadError, ProfileValidationError
from profile_readme_builder.export import export_profile_zip
from profile_readme_builder.loader import validate_profile_dict, validate_profile_yaml
from profile_readme_builder.models import ProfileConfig, ThemeName
from profile_readme_builder.rendering import generate_profile, render_readme

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
STATIC_DIR = WEB_DIR / "static"
TEMPLATES_DIR = WEB_DIR / "templates"


def _validation_errors_from_exc(exc: ProfileValidationError) -> list[ValidationErrorItem]:
    return [
        ValidationErrorItem(
            field=err.field or "<root>",
            message=err.message,
            error_type=err.error_type,
        )
        for err in exc.errors
    ]


def _render_preview_payload(profile: ProfileConfig) -> PreviewResponse:
    markdown = render_readme(profile)
    banner_svg = render_header_banner_svg(profile)
    stats_svg = (
        render_stats_card_svg(profile)
        if profile.display.is_section_visible("github_stats")
        and profile.display.github_stats.enabled
        else None
    )
    return PreviewResponse(
        markdown=markdown,
        theme=profile.display.theme.value,
        banner_svg=banner_svg,
        stats_svg=stats_svg,
        assets_svg=generate_theme_svgs(profile),
    )


def create_app(
    workspace_dir: Path | None = None,
    config_path: Path | None = None,
) -> FastAPI:
    """Create and configure the FastAPI Local Preview Studio application."""
    workspace = StudioWorkspace(
        workspace_dir=workspace_dir or Path.cwd(),
        config_path=config_path,
    )

    app = FastAPI(
        title="Profile README Builder — Local Preview Studio",
        version=__version__,
        docs_url=None,
        redoc_url=None,
    )
    app.state.workspace = workspace

    if STATIC_DIR.is_dir():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        index_file = TEMPLATES_DIR / "index.html"
        if not index_file.is_file():
            return HTMLResponse("<h1>Profile README Builder Studio</h1>", status_code=200)
        return HTMLResponse(index_file.read_text(encoding="utf-8"), status_code=200)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    @app.get("/api/profile")
    def get_profile() -> dict[str, Any]:
        yaml_text = workspace.read_config_yaml()
        profile = validate_profile_yaml(yaml_text, source="profile.yml")
        return {
            "profile": profile.model_dump(mode="json"),
            "yaml_text": yaml_text,
            "themes": [theme.value for theme in ThemeName],
        }

    @app.post("/api/validate", response_model=ValidationResponse)
    def validate_profile(payload: ProfilePayload | YamlPayload) -> ValidationResponse:
        try:
            if isinstance(payload, YamlPayload):
                profile = validate_profile_yaml(payload.yaml_text, source="profile.yml")
                yaml_text = payload.yaml_text
            else:
                profile = validate_profile_dict(payload.profile, source="profile.yml")
                yaml_text = workspace.dump_profile_yaml(profile)
            return ValidationResponse(
                valid=True,
                errors=[],
                profile=profile.model_dump(mode="json"),
                yaml_text=yaml_text,
            )
        except ProfileValidationError as exc:
            return ValidationResponse(valid=False, errors=_validation_errors_from_exc(exc))
        except ProfileLoadError as exc:
            return ValidationResponse(
                valid=False,
                errors=[
                    ValidationErrorItem(field="<yaml>", message=str(exc), error_type="yaml_error")
                ],
            )

    @app.post("/api/save", response_model=ValidationResponse)
    def save_profile(payload: ProfilePayload | YamlPayload) -> ValidationResponse:
        try:
            if isinstance(payload, YamlPayload):
                profile = workspace.save_config_yaml(payload.yaml_text)
                yaml_text = payload.yaml_text
            else:
                profile = validate_profile_dict(payload.profile, source="profile.yml")
                yaml_text = workspace.dump_profile_yaml(profile)
                workspace.save_config_yaml(yaml_text)
            return ValidationResponse(
                valid=True,
                errors=[],
                profile=profile.model_dump(mode="json"),
                yaml_text=yaml_text,
            )
        except ProfileValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=[err.model_dump() for err in _validation_errors_from_exc(exc)],
            ) from None
        except ProfileLoadError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None

    @app.post("/api/preview", response_model=PreviewResponse)
    def preview_profile(payload: ProfilePayload) -> PreviewResponse:
        try:
            profile = validate_profile_dict(payload.profile, source="profile.yml")
        except ProfileValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=[err.model_dump() for err in _validation_errors_from_exc(exc)],
            ) from None
        return _render_preview_payload(profile)

    @app.post("/api/theme", response_model=PreviewResponse)
    def change_theme(payload: ThemePayload) -> PreviewResponse:
        updated = dict(payload.profile)
        display = dict(updated.get("display") or {})
        display["theme"] = payload.theme
        updated["display"] = display
        try:
            profile = validate_profile_dict(updated, source="profile.yml")
        except ProfileValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=[err.model_dump() for err in _validation_errors_from_exc(exc)],
            ) from None
        return _render_preview_payload(profile)

    @app.post("/api/sections/visibility", response_model=PreviewResponse)
    def update_visibility(payload: VisibilityPayload) -> PreviewResponse:
        updated = dict(payload.profile)
        display = dict(updated.get("display") or {})
        display["section_visibility"] = payload.section_visibility
        updated["display"] = display
        try:
            profile = validate_profile_dict(updated, source="profile.yml")
        except ProfileValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=[err.model_dump() for err in _validation_errors_from_exc(exc)],
            ) from None
        return _render_preview_payload(profile)

    @app.post("/api/sections/ordering", response_model=PreviewResponse)
    def update_ordering(payload: OrderingPayload) -> PreviewResponse:
        updated = dict(payload.profile)
        display = dict(updated.get("display") or {})
        display["section_ordering"] = payload.section_ordering
        updated["display"] = display
        try:
            profile = validate_profile_dict(updated, source="profile.yml")
        except ProfileValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=[err.model_dump() for err in _validation_errors_from_exc(exc)],
            ) from None
        return _render_preview_payload(profile)

    @app.post("/api/generate", response_model=GenerateResponse)
    def generate_output(payload: ProfilePayload) -> GenerateResponse:
        try:
            profile = validate_profile_dict(payload.profile, source="profile.yml")
        except ProfileValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=[err.model_dump() for err in _validation_errors_from_exc(exc)],
            ) from None
        result = generate_profile(profile, workspace.output_dir)
        return GenerateResponse(
            readme_filename=result.readme_path.name,
            asset_filenames=[p.as_posix() for p in result.asset_paths.values()],
            message="Generated README.md and SVG assets in workspace output directory.",
        )

    @app.post("/api/export")
    def export_zip(payload: ProfilePayload) -> Response:
        try:
            profile = validate_profile_dict(payload.profile, source="profile.yml")
        except ProfileValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=[err.model_dump() for err in _validation_errors_from_exc(exc)],
            ) from None

        with tempfile.TemporaryDirectory() as tmp_dir:
            zip_path = export_profile_zip(profile, Path(tmp_dir) / "profile-readme.zip")
            zip_bytes = zip_path.read_bytes()

        return Response(
            content=zip_bytes,
            media_type="application/zip",
            headers={"Content-Disposition": 'attachment; filename="profile-readme.zip"'},
        )

    return app
