"""Workspace-confined file operations for the Local Preview Studio."""

from pathlib import Path

import yaml

from profile_readme_builder.exceptions import ProfileLoadError
from profile_readme_builder.loader import validate_profile_yaml
from profile_readme_builder.models import ProfileConfig

_FALLBACK_YAML = """basic:
  name: "Example Developer"
  github_username: "example-developer"
  professional_title: "Software Engineer"
  bio: "Building open-source developer tools."

display:
  theme: "dark-professional"
"""


class StudioWorkspace:
    """Manages safe, workspace-confined config and output paths."""

    def __init__(self, workspace_dir: Path, config_path: Path | None = None) -> None:
        self.workspace_dir = workspace_dir.resolve()
        target = config_path if config_path is not None else (self.workspace_dir / "profile.yml")
        self.config_path = self.resolve_safe_path(target)
        self.output_dir = self.resolve_safe_path(self.workspace_dir / "output")

    def resolve_safe_path(self, candidate: Path) -> Path:
        """Resolve a path and ensure it stays strictly inside workspace_dir."""
        resolved = (
            candidate.resolve()
            if candidate.is_absolute()
            else (self.workspace_dir / candidate).resolve()
        )
        try:
            resolved.relative_to(self.workspace_dir)
        except ValueError as exc:
            raise PermissionError("Access outside the configured workspace is forbidden.") from exc
        return resolved

    def read_config_yaml(self) -> str:
        """Read the workspace profile YAML, falling back to profile.example.yml."""
        if self.config_path.is_file():
            return self.config_path.read_text(encoding="utf-8")
        example_path = self.workspace_dir / "profile.example.yml"
        if example_path.is_file():
            return example_path.read_text(encoding="utf-8")
        return _FALLBACK_YAML

    def save_config_yaml(self, yaml_text: str) -> ProfileConfig:
        """Validate YAML and save it safely to the workspace config_path."""
        if not yaml_text.strip():
            raise ProfileLoadError("Profile YAML must not be empty.")
        profile = validate_profile_yaml(yaml_text, source=self.config_path.name)
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(yaml_text, encoding="utf-8")
        return profile

    @staticmethod
    def dump_profile_yaml(profile: ProfileConfig) -> str:
        """Serialize a validated ProfileConfig to clean YAML."""
        data = profile.model_dump(mode="json", exclude_none=True)
        return yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
