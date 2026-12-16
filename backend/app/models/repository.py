from pydantic import BaseModel, Field, field_validator

from app.utils.github_url import parse_github_url


class RepositoryRequest(BaseModel):
    """Incoming repository analysis request."""

    url: str = Field(
        min_length=1,
        max_length=300,
        examples=["https://github.com/Zyrus-txt/MergeMind"],
    )

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        value = value.strip()
        parse_github_url(value)
        return value


class RepositoryMetadata(BaseModel):
    """Basic information about a GitHub repository."""

    name: str
    full_name: str
    owner: str
    description: str | None = None
    url: str

    stars: int = Field(ge=0)
    forks: int = Field(ge=0)
    open_issues: int = Field(ge=0)

    language: str | None = None
    default_branch: str

    private: bool
    archived: bool

    created_at: str
    updated_at: str


class RepositoryLanguages(BaseModel):
    """Programming languages and their byte counts."""

    languages: dict[str, int]
    total_bytes: int = Field(ge=0)


class RepositoryFile(BaseModel):
    """A file or directory inside a repository."""

    path: str
    type: str
    size: int | None = None
    sha: str


class RepositoryTree(BaseModel):
    """Repository file structure."""

    branch: str
    files: list[RepositoryFile]
    truncated: bool


class RepositoryAnalysis(BaseModel):
    """Combined repository information."""

    metadata: RepositoryMetadata
    languages: RepositoryLanguages
    tree: RepositoryTree
