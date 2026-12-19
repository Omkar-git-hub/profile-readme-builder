"""Tests for safe profile repository publishing."""

from pathlib import Path

import pytest

from profile_readme_builder.github.publisher import (
    PublishValidationError,
    stage_publish_files,
)
from profile_readme_builder.models import BasicInfo, ProfileConfig
from profile_readme_builder.rendering import generate_profile


def test_stage_publish_files_validates_repo_name_and_preserves_unrelated(tmp_path: Path) -> None:
    """stage_publish_files copies only README.md + SVGs and preserves unrelated files."""
    profile = ProfileConfig(basic=BasicInfo(name="Example User", github_username="example-user"))
    gen_dir = tmp_path / "generated"
    generate_profile(profile, gen_dir)

    wrong_repo = tmp_path / "wrong-name"
    wrong_repo.mkdir()
    with pytest.raises(PublishValidationError, match="must be named 'example-user'"):
        stage_publish_files(profile, gen_dir, wrong_repo)

    repo_dir = tmp_path / "example-user"
    repo_dir.mkdir()
    (repo_dir / "NOTES.md").write_text("keep me", encoding="utf-8")

    plan = stage_publish_files(profile, gen_dir, repo_dir)
    assert (repo_dir / "README.md").is_file()
    assert (repo_dir / "assets" / "profile-banner.svg").is_file()
    assert (repo_dir / "NOTES.md").read_text(encoding="utf-8") == "keep me"
    assert len(plan.files_to_copy) >= 2

    # Refuses silent overwrite
    with pytest.raises(PublishValidationError, match="already exists"):
        stage_publish_files(profile, gen_dir, repo_dir, overwrite=False)

    stage_publish_files(profile, gen_dir, repo_dir, overwrite=True)
