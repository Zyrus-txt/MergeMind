from urllib.parse import quote

import httpx

from app.core.config import settings
from app.models.repository import (
    RepositoryFile,
    RepositoryLanguages,
    RepositoryMetadata,
    RepositoryTree,
)
from app.utils.github_url import parse_github_url


class GitHubService:
    """Service for communicating with the GitHub REST API."""

    BASE_URL = "https://api.github.com"

    def __init__(self):
        self.headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "MergeMind",
        }

        if settings.GITHUB_TOKEN:
            self.headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"

    async def _get(
        self,
        endpoint: str,
        params: dict | None = None,
    ) -> dict:
        """Send an asynchronous GET request to GitHub."""

        async with httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers=self.headers,
            timeout=20.0,
        ) as client:
            response = await client.get(
                endpoint,
                params=params,
            )

            response.raise_for_status()

            return response.json()

    async def get_repository(
        self,
        url: str,
    ) -> RepositoryMetadata:

        owner, repo = parse_github_url(url)

        data = await self._get(f"/repos/{owner}/{repo}")

        return RepositoryMetadata(
            name=data["name"],
            full_name=data["full_name"],
            owner=data["owner"]["login"],
            description=data.get("description"),
            url=data["html_url"],
            stars=data["stargazers_count"],
            forks=data["forks_count"],
            open_issues=data["open_issues_count"],
            language=data.get("language"),
            default_branch=data["default_branch"],
            private=data["private"],
            archived=data["archived"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )

    async def get_languages(
        self,
        url: str,
    ) -> RepositoryLanguages:

        owner, repo = parse_github_url(url)

        data = await self._get(f"/repos/{owner}/{repo}/languages")

        return RepositoryLanguages(
            languages=data,
            total_bytes=sum(data.values()),
        )

    async def get_file_tree(
        self,
        url: str,
        branch: str,
    ) -> RepositoryTree:

        owner, repo = parse_github_url(url)

        encoded_branch = quote(branch, safe="")

        data = await self._get(
            f"/repos/{owner}/{repo}/git/trees/{encoded_branch}",
            params={"recursive": "1"},
        )

        files = [
            RepositoryFile(
                path=item["path"],
                type=item["type"],
                size=item.get("size"),
                sha=item["sha"],
            )
            for item in data["tree"]
        ]

        return RepositoryTree(
            branch=branch,
            files=files,
            truncated=data.get("truncated", False),
        )
