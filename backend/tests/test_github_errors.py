from unittest.mock import AsyncMock

import httpx
import pytest

from app.core.exceptions import (
    GitHubAPIError,
    GitHubAuthenticationError,
    GitHubConnectionError,
    GitHubForbiddenError,
    GitHubRateLimitError,
    GitHubTimeoutError,
    RepositoryNotFoundError,
)
from app.services.github_service import GitHubService


@pytest.mark.parametrize(
    "status, expected_error",
    [
        (401, GitHubAuthenticationError),
        (403, GitHubForbiddenError),
        (404, RepositoryNotFoundError),
        (409, GitHubAPIError),
        (429, GitHubRateLimitError),
        (500, GitHubAPIError),
        (503, GitHubAPIError),
    ],
)
def test_http_errors(status, expected_error):
    response = httpx.Response(status)

    with pytest.raises(expected_error):
        GitHubService._handle_response(response)


def test_successful_response():
    response = httpx.Response(200)
    GitHubService._handle_response(response)


def test_primary_rate_limit():
    response = httpx.Response(
        403,
        headers={
            "X-RateLimit-Remaining": "0",
            "Retry-After": "60",
        },
    )

    with pytest.raises(GitHubRateLimitError) as exc:
        GitHubService._handle_response(response)

    assert exc.value.status_code == 429
    assert exc.value.retry_after == 60


def test_secondary_rate_limit():
    response = httpx.Response(
        403,
        json={"message": "Secondary rate limit exceeded"},
    )

    with pytest.raises(GitHubRateLimitError):
        GitHubService._handle_response(response)


@pytest.mark.asyncio
async def test_network_timeout(monkeypatch):
    mock_get = AsyncMock(side_effect=httpx.ReadTimeout("Request timed out"))

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    service = GitHubService()

    with pytest.raises(GitHubTimeoutError):
        await service._get("/test")


@pytest.mark.asyncio
async def test_connection_error(monkeypatch):
    mock_get = AsyncMock(side_effect=httpx.ConnectError("Connection failed"))

    monkeypatch.setattr(httpx.AsyncClient, "get", mock_get)

    service = GitHubService()

    with pytest.raises(GitHubConnectionError):
        await service._get("/test")
