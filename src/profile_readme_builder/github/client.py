"""Lightweight, optional public GitHub REST API client with caching and rate-limit handling."""

import json
import os
import time
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

GITHUB_API_BASE = "https://api.github.com"


class GitHubAPIError(Exception):
    """Raised when a GitHub API request fails."""


class GitHubRateLimitError(GitHubAPIError):
    """Raised when GitHub API rate limit is exceeded."""


@dataclass(frozen=True, slots=True)
class GitHubRepoInfo:
    """Public repository summary."""

    name: str
    full_name: str
    description: str | None
    html_url: str
    stars: int
    forks: int
    language: str | None


@dataclass(frozen=True, slots=True)
class GitHubProfileStats:
    """Aggregated public GitHub statistics (never fabricated)."""

    username: str
    public_repos: int
    followers: int
    total_stars: int
    total_forks: int
    top_languages: list[str] = field(default_factory=list)
    featured_repos: list[GitHubRepoInfo] = field(default_factory=list)


def redact_token(text: str, token: str | None) -> str:
    """Redact any occurrence of token from error/log strings."""
    if not token:
        return text
    return text.replace(token, "***")


class GitHubClient:
    """Optional public GitHub API client with in-memory TTL caching."""

    def __init__(
        self,
        *,
        token: str | None = None,
        timeout: float = 10.0,
        cache_ttl_seconds: int = 300,
    ) -> None:
        self._token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        self._timeout = timeout
        self._cache_ttl = cache_ttl_seconds
        self._cache: dict[str, tuple[float, Any]] = {}

    def _get_json(self, path: str) -> Any:
        now = time.monotonic()
        cached = self._cache.get(path)
        if cached is not None:
            expires_at, payload = cached
            if now < expires_at:
                return payload

        url = f"{GITHUB_API_BASE}{path}"
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-readme-builder",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"

        req = urllib.request.Request(url, headers=headers, method="GET")  # noqa: S310
        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:  # noqa: S310
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            remaining = exc.headers.get("X-RateLimit-Remaining") if exc.headers else None
            if exc.code in {403, 429} and remaining == "0":
                raise GitHubRateLimitError("GitHub API rate limit exceeded.") from None
            if exc.code == 404:
                raise GitHubAPIError(f"GitHub resource not found: {path}") from None
            msg = redact_token(f"GitHub API HTTP {exc.code} for {path}", self._token)
            raise GitHubAPIError(msg) from None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            msg = redact_token(f"GitHub API request failed: {exc}", self._token)
            raise GitHubAPIError(msg) from None

        if self._cache_ttl > 0:
            self._cache[path] = (now + self._cache_ttl, data)
        return data

    def fetch_profile_stats(
        self,
        username: str,
        *,
        max_languages: int = 6,
        featured_repo_names: list[str] | None = None,
    ) -> GitHubProfileStats:
        """Fetch public user profile and repository statistics."""
        user_data = self._get_json(f"/users/{username}")
        repos_data = self._get_json(f"/users/{username}/repos?per_page=100&type=owner&sort=updated")

        if not isinstance(user_data, dict) or not isinstance(repos_data, list):
            raise GitHubAPIError("Unexpected response format from GitHub API.")

        total_stars = 0
        total_forks = 0
        lang_counts: Counter[str] = Counter()
        repos_by_name: dict[str, GitHubRepoInfo] = {}

        for raw in repos_data:
            if not isinstance(raw, dict):
                continue
            stars = int(raw.get("stargazers_count") or 0)
            forks = int(raw.get("forks_count") or 0)
            lang = raw.get("language")
            total_stars += stars
            total_forks += forks
            if isinstance(lang, str) and lang:
                lang_counts[lang] += 1

            name = str(raw.get("name") or "")
            if name:
                repos_by_name[name] = GitHubRepoInfo(
                    name=name,
                    full_name=str(raw.get("full_name") or f"{username}/{name}"),
                    description=raw.get("description"),
                    html_url=str(raw.get("html_url") or f"https://github.com/{username}/{name}"),
                    stars=stars,
                    forks=forks,
                    language=lang if isinstance(lang, str) else None,
                )

        featured: list[GitHubRepoInfo] = []
        if featured_repo_names:
            for repo_name in featured_repo_names:
                if repo_name in repos_by_name:
                    featured.append(repos_by_name[repo_name])

        return GitHubProfileStats(
            username=username,
            public_repos=int(user_data.get("public_repos") or 0),
            followers=int(user_data.get("followers") or 0),
            total_stars=total_stars,
            total_forks=total_forks,
            top_languages=[lang for lang, _ in lang_counts.most_common(max_languages)],
            featured_repos=featured,
        )
