import pytest
from pydantic import ValidationError

from app.models.repository import RepositoryRequest
from app.utils.github_url import parse_github_url


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/Zyrus-txt/MergeMind",
        "https://github.com/Zyrus-txt/MergeMind/",
        "https://github.com/Zyrus-txt/MergeMind.git",
        " https://github.com/Zyrus-txt/MergeMind ",
    ],
)
def test_valid_github_urls(url):
    assert parse_github_url(url) == (
        "Zyrus-txt",
        "MergeMind",
    )


@pytest.mark.parametrize(
    "url",
    [
        "",
        "https://google.com/owner/repo",
        "https://github.com/Zyrus-txt",
        "http://github.com/owner/repo",
        "https://github.com/owner/repo/issues",
        "https://github.com.evil.com/owner/repo",
        "https://github.com/owner/..",
        "https://github.com/owner/.git",
        "https://github.com/owner/repo?query=test",
    ],
)
def test_invalid_github_urls(url):
    with pytest.raises(ValueError):
        parse_github_url(url)


def test_valid_repository_request():
    request = RepositoryRequest(url="https://github.com/Zyrus-txt/MergeMind")

    assert request.url == ("https://github.com/Zyrus-txt/MergeMind")


def test_invalid_repository_request():
    with pytest.raises(ValidationError):
        RepositoryRequest(url="invalid-url")
