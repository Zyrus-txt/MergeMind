from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.api.repository import get_github_service
from app.core.exceptions import (
    GitHubRateLimitError,
    RepositoryNotFoundError,
)
from app.main import app
from app.models.repository import (
    RepositoryLanguages,
    RepositoryMetadata,
    RepositoryTree,
)
from app.services.github_service import GitHubService

REPO_URL = "https://github.com/Zyrus-txt/MergeMind"

client = TestClient(app)


@pytest.fixture
def mock_service():
    service = AsyncMock(spec=GitHubService)

    service.get_repository.return_value = RepositoryMetadata(
        name="MergeMind",
        full_name="Zyrus-txt/MergeMind",
        owner="Zyrus-txt",
        description="Code analysis platform",
        url=REPO_URL,
        stars=10,
        forks=2,
        open_issues=0,
        language="Python",
        default_branch="main",
        private=False,
        archived=False,
        created_at="2026-12-16T00:00:00Z",
        updated_at="2026-12-16T00:00:00Z",
    )

    service.get_languages.return_value = RepositoryLanguages(
        languages={"Python": 1000},
        total_bytes=1000,
    )

    service.get_file_tree.return_value = RepositoryTree(
        branch="main",
        files=[],
        truncated=False,
    )

    app.dependency_overrides[get_github_service] = lambda: service

    yield service

    app.dependency_overrides.pop(get_github_service, None)


def test_repository_metadata(mock_service):
    response = client.post(
        "/api/repository/metadata",
        json={"url": REPO_URL},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "MergeMind"


def test_repository_languages(mock_service):
    response = client.post(
        "/api/repository/languages",
        json={"url": REPO_URL},
    )

    assert response.status_code == 200
    assert response.json()["total_bytes"] == 1000


def test_repository_tree(mock_service):
    response = client.post(
        "/api/repository/tree",
        json={"url": REPO_URL},
    )

    assert response.status_code == 200
    assert response.json()["branch"] == "main"

    mock_service.get_file_tree.assert_awaited_once_with(
        REPO_URL,
        "main",
    )


def test_repository_analysis(mock_service):
    response = client.post(
        "/api/repository/analyze",
        json={"url": REPO_URL},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["metadata"]["name"] == "MergeMind"
    assert data["languages"]["total_bytes"] == 1000
    assert data["tree"]["branch"] == "main"


def test_invalid_repository_url(mock_service):
    response = client.post(
        "/api/repository/analyze",
        json={"url": "invalid-url"},
    )

    assert response.status_code == 422

    mock_service.get_repository.assert_not_awaited()


def test_repository_not_found(mock_service):
    mock_service.get_repository.side_effect = RepositoryNotFoundError()

    response = client.post(
        "/api/repository/analyze",
        json={"url": REPO_URL},
    )

    assert response.status_code == 404
    assert response.json()["error"]["type"] == ("RepositoryNotFoundError")


def test_repository_rate_limit(mock_service):
    mock_service.get_repository.side_effect = GitHubRateLimitError(retry_after=60)

    response = client.post(
        "/api/repository/analyze",
        json={"url": REPO_URL},
    )

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"
    assert response.json()["error"]["retry_after"] == 60


@pytest.mark.parametrize(
    "endpoint",
    ["metadata", "languages", "tree", "analyze"],
)
def test_private_repository_blocked(mock_service, endpoint):
    mock_service.get_repository.return_value.private = True

    response = client.post(
        f"/api/repository/{endpoint}",
        json={"url": REPO_URL},
    )

    assert response.status_code == 403

    mock_service.get_languages.assert_not_awaited()
    mock_service.get_file_tree.assert_not_awaited()
