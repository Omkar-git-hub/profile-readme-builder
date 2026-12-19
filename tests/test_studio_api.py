"""Tests for the FastAPI Local Preview Studio API, workspace security, and exports."""

import io
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from profile_readme_builder import ThemeName
from profile_readme_builder.api import create_app
from profile_readme_builder.api.workspace import StudioWorkspace


def test_studio_health_and_index(tmp_path: Path) -> None:
    """GET / and /api/health return 200 OK."""
    client = TestClient(create_app(workspace_dir=tmp_path))
    assert client.get("/").status_code == 200
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"


def test_studio_profile_validate_save_preview_generate_export(tmp_path: Path) -> None:
    """End-to-end API flow: load, validate, save, theme, sections, generate, and export."""
    client = TestClient(create_app(workspace_dir=tmp_path))

    prof_res = client.get("/api/profile")
    assert prof_res.status_code == 200
    profile = prof_res.json()["profile"]
    assert set(prof_res.json()["themes"]) == {theme.value for theme in ThemeName}

    # Validate valid & invalid YAML
    ok_val = client.post("/api/validate", json={"profile": profile})
    assert ok_val.status_code == 200
    assert ok_val.json()["valid"] is True

    bad_val = client.post("/api/validate", json={"yaml_text": "basic:\n  github_username: bad--u"})
    assert bad_val.status_code == 200
    assert bad_val.json()["valid"] is False
    assert any(e["field"] == "basic.github_username" for e in bad_val.json()["errors"])

    # Save YAML
    save_res = client.post("/api/save", json={"profile": profile})
    assert save_res.status_code == 200
    assert (tmp_path / "profile.yml").is_file()

    # Theme switch
    theme_res = client.post("/api/theme", json={"profile": profile, "theme": "glass-neofetch"})
    assert theme_res.status_code == 200
    assert "<!-- Theme: glass-neofetch -->" in theme_res.json()["markdown"]

    # Section visibility & ordering
    vis_res = client.post(
        "/api/sections/visibility",
        json={"profile": profile, "section_visibility": {"education": False}},
    )
    assert vis_res.status_code == 200
    assert "## Education" not in vis_res.json()["markdown"]

    ord_res = client.post(
        "/api/sections/ordering",
        json={"profile": profile, "section_ordering": ["basic", "social"]},
    )
    assert ord_res.status_code == 200

    # Generate README + SVGs
    gen_res = client.post("/api/generate", json={"profile": profile})
    assert gen_res.status_code == 200
    assert (tmp_path / "output" / "README.md").is_file()
    assert (tmp_path / "output" / "assets" / "profile-banner.svg").is_file()

    # Export ZIP
    exp_res = client.post("/api/export", json={"profile": profile})
    assert exp_res.status_code == 200
    assert exp_res.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(exp_res.content), "r") as zf:
        assert "README.md" in zf.namelist()
        assert "assets/profile-banner.svg" in zf.namelist()


def test_workspace_blocks_path_traversal(tmp_path: Path) -> None:
    """StudioWorkspace forbids accessing files outside workspace_dir."""
    ws = StudioWorkspace(workspace_dir=tmp_path)
    with pytest.raises(PermissionError, match="outside the configured workspace"):
        ws.resolve_safe_path(Path("../outside.yml"))

    with pytest.raises(PermissionError, match="outside the configured workspace"):
        StudioWorkspace(workspace_dir=tmp_path, config_path=tmp_path.parent / "secret.yml")


def test_preview_sanitizes_script_tags(tmp_path: Path) -> None:
    """Preview endpoint strips <script> tags from Markdown and escapes SVG."""
    client = TestClient(create_app(workspace_dir=tmp_path))
    profile = client.get("/api/profile").json()["profile"]
    profile["basic"]["bio"] = 'Hi <script>alert("xss")</script>'
    res = client.post("/api/preview", json={"profile": profile})
    assert res.status_code == 200
    assert "<script>" not in res.json()["markdown"]
    assert "<script>" not in res.json()["banner_svg"]
