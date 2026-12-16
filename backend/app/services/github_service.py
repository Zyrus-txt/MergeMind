import time
from urllib.parse import quote

import httpx
from pydantic import ValidationError

from app.core.config import settings
from app.core.exceptions import (
    GitHubAPIError,
    GitHubAuthenticationError,
    GitHubConnectionError,
    GitHubForbiddenError,
    GitHubRateLimitError,
    GitHubTimeoutError,
    RepositoryNotFoundError,
)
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

    def __init__(self, use_token: bool = False):
        self.headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "MergeMind",
        }

        if use_token and settings.GITHUB_TOKEN:
            self.headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"

    @staticmethod
    def _get_retry_after(
        response: httpx.Response,
    ) -> int | None:
        """Calculate the recommended retry delay."""

        retry_after = response.headers.get("Retry-After")

        if retry_after and retry_after.isdigit():
            return int(retry_after)

        remaining = response.headers.get("X-RateLimit-Remaining")

        reset = response.headers.get("X-RateLimit-Reset")

        if remaining == "0" and reset and reset.isdigit():
            return max(1, int(reset) - int(time.time()))

        return None

    @staticmethod
    def _handle_response(response: httpx.Response):
        """Convert HTTP failures into custom exceptions."""

        status = response.status_code

        if 200 <= status < 300:
            return

        if status == 401:
            raise GitHubAuthenticationError()

        if status == 404:
            raise RepositoryNotFoundError()

        if status in (403, 429):
            remaining = response.headers.get("X-RateLimit-Remaining")

            message = response.text.lower()

            is_rate_limited = (
                status == 429
                or remaining == "0"
                or "Retry-After" in response.headers
                or "rate limit" in message
                or "secondary rate" in message
            )

            if is_rate_limited:
                raise GitHubRateLimitError(
                    retry_after=GitHubService._get_retry_after(response)
                )

            raise GitHubForbiddenError()

        if status == 409:
            raise GitHubAPIError(
                "Repository conflict. The repository may be empty.",
                status_code=409,
            )

        if status >= 500:
            raise GitHubAPIError(
                "GitHub is temporarily unavailable.",
                status_code=502,
            )

        raise GitHubAPIError(
            "Unexpected response from GitHub.",
            status_code=502,
        )

    async def _get(
        self,
        endpoint: str,
        params: dict | None = None,
    ) -> dict:
        """Send a GET request with controlled error handling."""

        try:
            async with httpx.AsyncClient(
                base_url=self.BASE_URL,
                headers=self.headers,
                timeout=20.0,
            ) as client:
                response = await client.get(
                    endpoint,
                    params=params,
                )

                self._handle_response(response)

                try:
                    data = response.json()

                except ValueError as exc:
                    raise GitHubAPIError("GitHub returned invalid JSON.") from exc

                if not isinstance(data, dict):
                    raise GitHubAPIError("Unexpected GitHub response format.")

                return data

        except httpx.TimeoutException as exc:
            raise GitHubTimeoutError() from exc

        except httpx.RequestError as exc:
            raise GitHubConnectionError() from exc

    async def get_repository(
        self,
        url: str,
    ) -> RepositoryMetadata:
        """Retrieve and validate repository metadata."""

        owner, repo = parse_github_url(url)

        data = await self._get(f"/repos/{owner}/{repo}")

        try:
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

        except (KeyError, TypeError, ValidationError) as exc:
            raise GitHubAPIError(
                "Invalid repository metadata received from GitHub."
            ) from exc

    async def get_languages(
        self,
        url: str,
    ) -> RepositoryLanguages:
        """Retrieve and validate programming language data."""

        owner, repo = parse_github_url(url)

        data = await self._get(f"/repos/{owner}/{repo}/languages")

        try:
            if any(type(value) is not int or value < 0 for value in data.values()):
                raise ValueError("Invalid language byte count.")

            return RepositoryLanguages(
                languages=data,
                total_bytes=sum(data.values()),
            )

        except (TypeError, ValueError) as exc:
            raise GitHubAPIError("Invalid language data received from GitHub.") from exc

    async def get_file_tree(
        self,
        url: str,
        branch: str,
    ) -> RepositoryTree:
        """Retrieve and validate the repository file tree."""

        owner, repo = parse_github_url(url)

        encoded_branch = quote(branch, safe="")

        data = await self._get(
            f"/repos/{owner}/{repo}/git/trees/{encoded_branch}",
            params={"recursive": "1"},
        )

        try:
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

        except (
            KeyError,
            TypeError,
            AttributeError,
            ValidationError,
        ) as exc:
            raise GitHubAPIError(
                "Invalid repository tree received from GitHub."
            ) from exc
