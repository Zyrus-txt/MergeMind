from unittest.mock import AsyncMock

import pytest

from app.services.github_service import GitHubService

REPO_URL = "https://github.com/Zyrus-txt/MergeMind"


@pytest.mark.asyncio
async def test_get_repository(monkeypatch):
    service = GitHubService()

    mock_response = {
        "name": "MergeMind",
        "full_name": "Zyrus-txt/MergeMind",
        "owner": {"login": "Zyrus-txt"},
        "description": "Code analysis platform",
        "html_url": REPO_URL,
        "stargazers_count": 10,
        "forks_count": 2,
        "open_issues_count": 3,
        "language": "Python",
        "default_branch": "main",
        "private": False,
        "archived": False,
        "created_at": "2026-12-16T00:00:00Z",
        "updated_at": "2026-12-16T00:00:00Z",
    }

    mock_get = AsyncMock(return_value=mock_response)

    monkeypatch.setattr(service, "_get", mock_get)

    result = await service.get_repository(REPO_URL)

    assert result.name == "MergeMind"
    assert result.owner == "Zyrus-txt"
    assert result.stars == 10
    assert result.forks == 2
    assert result.language == "Python"

    mock_get.assert_awaited_once_with("/repos/Zyrus-txt/MergeMind")


@pytest.mark.asyncio
async def test_get_languages(monkeypatch):
    service = GitHubService()

    mock_get = AsyncMock(
        return_value={
            "Python": 8000,
            "JavaScript": 2000,
        }
    )

    monkeypatch.setattr(service, "_get", mock_get)

    result = await service.get_languages(REPO_URL)

    assert result.total_bytes == 10000
    assert result.languages["Python"] == 8000

    mock_get.assert_awaited_once_with("/repos/Zyrus-txt/MergeMind/languages")


@pytest.mark.asyncio
async def test_get_file_tree(monkeypatch):
    service = GitHubService()

    mock_response = {
        "tree": [
            {
                "path": "backend/app/main.py",
                "type": "blob",
                "size": 500,
                "sha": "abc123",
            },
            {
                "path": "backend/app",
                "type": "tree",
                "sha": "def456",
            },
        ],
        "truncated": False,
    }

    mock_get = AsyncMock(return_value=mock_response)

    monkeypatch.setattr(service, "_get", mock_get)

    result = await service.get_file_tree(
        REPO_URL,
        "main",
    )

    assert result.branch == "main"
    assert len(result.files) == 2
    assert result.files[0].path == "backend/app/main.py"
    assert result.files[1].size is None
    assert result.truncated is False

    mock_get.assert_awaited_once_with(
        "/repos/Zyrus-txt/MergeMind/git/trees/main",
        params={"recursive": "1"},
    )
