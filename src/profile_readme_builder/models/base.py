"""Shared base types, enums, and validators for profile configuration models."""

import re
from enum import StrEnum
from typing import Annotated, Any
from urllib.parse import urlparse

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict

GITHUB_USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")


class ThemeName(StrEnum):
    """Supported README visual themes."""

    DARK_PROFESSIONAL = "dark-professional"
    LIGHT_PROFESSIONAL = "light-professional"
    TERMINAL = "terminal"
    NEON = "neon"
    MINIMAL = "minimal"
    RECRUITER_READY = "recruiter-ready"
    DEVELOPER_PORTFOLIO = "developer-portfolio"
    CREATIVE_PORTFOLIO = "creative-portfolio"
    CREATIVE_DEVELOPER = "creative-developer"
    EXECUTIVE_PROFILE = "executive-profile"
    FOUNDER = "founder"
    STUDENT = "student"
    RESUME_README = "resume-readme"
    CASE_STUDY = "case-study"
    CASE_FILE = "case-file"
    FRONT_PAGE = "front-page"
    EVERYTHING_HUB = "everything-hub"
    EDITORIAL_CARD = "editorial-card"
    EDITORIAL_MAGAZINE = "editorial-magazine"
    MAGAZINE = "magazine"
    MONOSPACE_CV = "monospace-cv"
    ENGINEER = "engineer"
    FRONTEND_DEVELOPER = "frontend-developer"
    BACKEND_DEVELOPER = "backend-developer"
    DEVOPS_ENGINEER = "devops-engineer"
    DATA_LAB = "data-lab"
    AI_ENGINEER = "ai-engineer"
    COMPETITIVE_PROGRAMMER = "competitive-programmer"
    OPEN_SOURCE_MAINTAINER = "open-source-maintainer"
    OSS_BUILDER = "oss-builder"
    OPEN_SOURCE_PROOF = "open-source-proof"
    PROJECT_SHOWCASE = "project-showcase"
    PROJECT_MAP = "project-map"
    BLUEPRINT_CAD = "blueprint-cad"
    PLAIN_TERMINAL = "plain-terminal"
    HACKER_TERMINAL = "hacker-terminal"
    RETRO_GAMER = "retro-gamer"
    ARCADE_CABINET = "arcade-cabinet"
    GAME_NIGHT = "game-night"
    PIXEL_RPG_HUD = "pixel-rpg-hud"
    MINECRAFT = "minecraft"
    MARIO = "mario"
    VALORANT = "valorant"
    BATMAN = "batman"
    STAR_WARS = "star-wars"
    GAME_MODE = "game-mode"
    SNAKE_TRAIL = "snake-trail"
    SNAKE_EAT_GRAPH = "snake-eat-graph"
    PAC_MAN_GRAPH = "pac-man-graph"
    CHESS_REPLAY = "chess-replay"
    CODE_PET = "code-pet"
    ACHIEVEMENT_SHELF = "achievement-shelf"
    CHARACTER_SHEET = "character-sheet"
    PLAYABLE_SIGNAL = "playable-signal"
    AQUARIUM = "aquarium"
    CYBER_BLUE = "cyber-blue"


class BuiltInSection(StrEnum):
    """Built-in profile sections that can be ordered and toggled."""

    BASIC = "basic"
    ABOUT = "about"
    SKILLS = "skills"
    PROJECTS = "projects"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    SOCIAL = "social"
    GITHUB_STATS = "github_stats"


def normalize_theme_value(value: Any) -> Any:
    """Normalize human-friendly theme names (e.g. 'Dark Professional') to enum values."""
    if isinstance(value, ThemeName):
        return value
    if not isinstance(value, str):
        return value
    normalized = re.sub(r"[\s_]+", "-", value.strip().lower())
    return normalized


def strip_str(value: Any) -> Any:
    """Strip leading and trailing whitespace from strings."""
    if isinstance(value, str):
        return value.strip()
    return value


def empty_to_none(value: Any) -> Any:
    """Convert blank strings to None after stripping."""
    if value is None:
        return None
    if isinstance(value, str):
        stripped = value.strip()
        return stripped if stripped else None
    return value


def ensure_non_empty(value: str) -> str:
    """Ensure a stripped string is not empty."""
    if not value:
        raise ValueError("Value must not be empty.")
    return value


def validate_http_url(value: str) -> str:
    """Validate that a URL uses http:// or https:// and has a valid network location."""
    if any(ch.isspace() for ch in value):
        raise ValueError("URL must not contain whitespace.")
    parsed = urlparse(value)
    if parsed.scheme.lower() not in {"http", "https"}:
        raise ValueError("URL must start with 'http://' or 'https://'.")
    if not parsed.netloc:
        raise ValueError("URL must include a valid domain/host.")
    return value


def validate_optional_http_url(value: str | None) -> str | None:
    """Validate an optional HTTP(S) URL."""
    if value is None:
        return None
    return validate_http_url(value)


def clean_string_list(value: Any) -> Any:
    """Strip items, drop blanks, and deduplicate while preserving order."""
    if not isinstance(value, list):
        return value
    seen: set[str] = set()
    cleaned: list[str] = []
    for item in value:
        if not isinstance(item, str):
            cleaned.append(item)
            continue
        stripped = item.strip()
        if not stripped or stripped in seen:
            continue
        seen.add(stripped)
        cleaned.append(stripped)
    return cleaned


def validate_github_username(value: str) -> str:
    """Validate GitHub username rules (1-39 chars, alphanumeric or single hyphens)."""
    if not GITHUB_USERNAME_RE.match(value):
        raise ValueError(
            "Invalid GitHub username. Must be 1-39 characters, start and end with an "
            "alphanumeric character, and contain no consecutive hyphens."
        )
    return value


NonEmptyStr = Annotated[str, BeforeValidator(strip_str), AfterValidator(ensure_non_empty)]
OptionalCleanStr = Annotated[str | None, BeforeValidator(empty_to_none)]
SafeHttpUrl = Annotated[str, BeforeValidator(strip_str), AfterValidator(validate_http_url)]
OptionalSafeHttpUrl = Annotated[
    str | None,
    BeforeValidator(empty_to_none),
    AfterValidator(validate_optional_http_url),
]
CleanStrList = Annotated[list[str], BeforeValidator(clean_string_list)]
GitHubUsername = Annotated[
    str,
    BeforeValidator(strip_str),
    AfterValidator(validate_github_username),
]


class ProfileBaseModel(BaseModel):
    """Base Pydantic model with strict unknown-field rejection and whitespace stripping."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True,
    )
