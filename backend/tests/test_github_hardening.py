from unittest.mock import AsyncMock

import pytest

from app.api.repository import get_github_service
from app.core.config import settings
from app.core.exceptions import GitHubAPIError
from app.services.github_service import GitHubService
from app.utils.github_url import parse_github_url

REPO_URL = "https://github.com/fastapi/fastapi"


# ==========================================
# Credential isolation tests
# ==========================================


def test_default_service_has_no_token(monkeypatch):
    monkeypatch.setattr(
        settings,
        "GITHUB_TOKEN",
        "test-token",
    )

    service = GitHubService()

    assert "Authorization" not in service.headers


def test_authenticated_service_has_token(monkeypatch):
    monkeypatch.setattr(
        settings,
        "GITHUB_TOKEN",
        "test-token",
    )

    service = GitHubService(use_token=True)

    assert service.headers["Authorization"] == ("Bearer test-token")


def test_missing_token(monkeypatch):
    monkeypatch.setattr(
        settings,
        "GITHUB_TOKEN",
        "",
    )

    service = GitHubService(use_token=True)

    assert "Authorization" not in service.headers


def test_public_dependency_has_no_token(monkeypatch):
    monkeypatch.setattr(
        settings,
        "GITHUB_TOKEN",
        "test-token",
    )

    service = get_github_service()

    assert "Authorization" not in service.headers


# ==========================================
# Repository URL security tests
# ==========================================


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/Kevin/project",
        "https://github.com/user/..",
        "https://github.com.evil.com/user/repo",
        "https://github.com/user/repo?token=123",
    ],
)
def test_unsafe_repository_urls(url):
    with pytest.raises(ValueError):
        parse_github_url(url)


# ==========================================
# Invalid repository metadata test
# ==========================================


@pytest.mark.asyncio
async def test_invalid_metadata(monkeypatch):
    service = GitHubService()

    monkeypatch.setattr(
        service,
        "_get",
        AsyncMock(return_value={}),
    )

    with pytest.raises(GitHubAPIError) as exc:
        await service.get_repository(REPO_URL)

    assert exc.value.status_code == 502


# ==========================================
# Invalid language response tests
# ==========================================


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "data",
    [
        {"Python": -100},
        {"Python": "invalid"},
        {"Python": True},
    ],
)
async def test_invalid_language_data(
    monkeypatch,
    data,
):
    service = GitHubService()

    monkeypatch.setattr(
        service,
        "_get",
        AsyncMock(return_value=data),
    )

    with pytest.raises(GitHubAPIError) as exc:
        await service.get_languages(REPO_URL)

    assert exc.value.status_code == 502


# ==========================================
# Invalid repository tree test
# ==========================================


@pytest.mark.asyncio
async def test_invalid_tree(monkeypatch):
    service = GitHubService()

    monkeypatch.setattr(
        service,
        "_get",
        AsyncMock(return_value={"invalid": []}),
    )

    with pytest.raises(GitHubAPIError) as exc:
        await service.get_file_tree(
            REPO_URL,
            "master",
        )

    assert exc.value.status_code == 502
