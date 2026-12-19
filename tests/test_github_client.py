"""Tests for the optional public GitHub API client."""

import io
import json
import urllib.error
from email.message import Message
from unittest.mock import patch

import pytest

from profile_readme_builder.github import (
    GitHubAPIError,
    GitHubClient,
    GitHubRateLimitError,
    redact_token,
)


class _FakeResponse:
    def __init__(self, payload: object) -> None:
        self._data = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._data

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None


def test_fetch_profile_stats_success_and_caching() -> None:
    """GitHubClient aggregates stars, forks, languages, and caches responses."""
    user_payload = {"public_repos": 2, "followers": 10}
    repos_payload = [
        {
            "name": "alpha",
            "full_name": "example-user/alpha",
            "description": "First repo",
            "html_url": "https://github.com/example-user/alpha",
            "stargazers_count": 5,
            "forks_count": 2,
            "language": "Python",
        },
        {
            "name": "beta",
            "full_name": "example-user/beta",
            "description": "Second repo",
            "html_url": "https://github.com/example-user/beta",
            "stargazers_count": 3,
            "forks_count": 1,
            "language": "TypeScript",
        },
    ]

    with patch("urllib.request.urlopen") as mock_open:
        mock_open.side_effect = [_FakeResponse(user_payload), _FakeResponse(repos_payload)]
        client = GitHubClient(cache_ttl_seconds=60)
        stats = client.fetch_profile_stats("example-user", featured_repo_names=["alpha"])
        # Second call should hit cache without calling urlopen again
        stats_cached = client.fetch_profile_stats("example-user", featured_repo_names=["alpha"])

    assert mock_open.call_count == 2
    assert stats == stats_cached
    assert stats.total_stars == 8
    assert stats.total_forks == 3
    assert stats.top_languages == ["Python", "TypeScript"]
    assert [r.name for r in stats.featured_repos] == ["alpha"]


def test_rate_limit_and_not_found_and_network_errors() -> None:
    """Rate limits, 404s, and network errors raise clear GitHubAPIError subclasses."""
    headers = Message()
    headers["X-RateLimit-Remaining"] = "0"
    rate_err = urllib.error.HTTPError(
        "https://api.github.com", 403, "Forbidden", headers, io.BytesIO()
    )

    with patch("urllib.request.urlopen", side_effect=rate_err):
        client = GitHubClient()
        with pytest.raises(GitHubRateLimitError, match="rate limit"):
            client.fetch_profile_stats("example-user")

    not_found = urllib.error.HTTPError(
        "https://api.github.com", 404, "Not Found", Message(), io.BytesIO()
    )
    with (
        patch("urllib.request.urlopen", side_effect=not_found),
        pytest.raises(GitHubAPIError, match="not found"),
    ):
        GitHubClient().fetch_profile_stats("missing-user")

    with (
        patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")),
        pytest.raises(GitHubAPIError, match="offline"),
    ):
        GitHubClient().fetch_profile_stats("example-user")


def test_redact_token() -> None:
    """redact_token masks secret tokens from error text."""
    assert redact_token("Bearer ghp_secret123 failed", "ghp_secret123") == "Bearer *** failed"
