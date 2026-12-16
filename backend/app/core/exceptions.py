class GitHubAPIError(Exception):
    """Base exception for GitHub API failures."""

    def __init__(
        self,
        message: str,
        status_code: int = 502,
        retry_after: int | None = None,
    ):
        super().__init__(message)

        self.message = message
        self.status_code = status_code
        self.retry_after = retry_after


class RepositoryNotFoundError(GitHubAPIError):
    def __init__(self):
        super().__init__(
            "Repository not found or inaccessible.",
            status_code=404,
        )


class GitHubAuthenticationError(GitHubAPIError):
    def __init__(self):
        super().__init__(
            "GitHub authentication failed.",
            status_code=502,
        )


class GitHubRateLimitError(GitHubAPIError):
    def __init__(self, retry_after: int | None = None):
        super().__init__(
            "GitHub API rate limit exceeded.",
            status_code=429,
            retry_after=retry_after,
        )


class GitHubForbiddenError(GitHubAPIError):
    def __init__(self):
        super().__init__(
            "Access to this repository is forbidden.",
            status_code=403,
        )


class GitHubTimeoutError(GitHubAPIError):
    def __init__(self):
        super().__init__(
            "GitHub API request timed out.",
            status_code=504,
        )


class GitHubConnectionError(GitHubAPIError):
    def __init__(self):
        super().__init__(
            "Unable to connect to GitHub.",
            status_code=503,
        )
