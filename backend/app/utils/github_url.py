import re

GITHUB_URL_PATTERN = re.compile(
    r"https://github\.com/"
    r"([a-zA-Z0-9-]{1,39})/"
    r"([a-zA-Z0-9_.-]+)/?",
    re.IGNORECASE | re.ASCII,
)


def parse_github_url(url: str) -> tuple[str, str]:
    """Extract the owner and repository from a GitHub URL."""

    url = url.strip()

    match = GITHUB_URL_PATTERN.fullmatch(url)

    if not match:
        raise ValueError(
            "Invalid GitHub repository URL. "
            "Expected https://github.com/owner/repository"
        )

    owner, repo = match.groups()

    if repo.lower().endswith(".git"):
        repo = repo[:-4]

    if owner.startswith("-") or owner.endswith("-") or "--" in owner:
        raise ValueError("Invalid GitHub owner name.")

    if not repo or repo in {".", ".."} or len(repo) > 100:
        raise ValueError("Invalid GitHub repository name.")

    return owner, repo
