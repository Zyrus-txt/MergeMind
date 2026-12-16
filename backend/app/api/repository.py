import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.exceptions import GitHubForbiddenError
from app.models.repository import (
    RepositoryAnalysis,
    RepositoryLanguages,
    RepositoryMetadata,
    RepositoryRequest,
    RepositoryTree,
)
from app.services.github_service import GitHubService

router = APIRouter(
    prefix="/repository",
    tags=["Repository"],
)


def get_github_service() -> GitHubService:
    """Provide an unauthenticated public GitHub service."""

    return GitHubService(use_token=False)


GitHubDependency = Annotated[
    GitHubService,
    Depends(get_github_service),
]


async def get_public_metadata(
    url: str,
    service: GitHubService,
) -> RepositoryMetadata:
    """Retrieve metadata and restrict access to public repositories."""

    metadata = await service.get_repository(url)

    if metadata.private:
        raise GitHubForbiddenError()

    return metadata


@router.post(
    "/metadata",
    response_model=RepositoryMetadata,
)
async def repository_metadata(
    request: RepositoryRequest,
    service: GitHubDependency,
):
    """Retrieve repository metadata."""

    return await get_public_metadata(
        request.url,
        service,
    )


@router.post(
    "/languages",
    response_model=RepositoryLanguages,
)
async def repository_languages(
    request: RepositoryRequest,
    service: GitHubDependency,
):
    """Retrieve programming language distribution."""

    await get_public_metadata(
        request.url,
        service,
    )

    return await service.get_languages(request.url)


@router.post(
    "/tree",
    response_model=RepositoryTree,
)
async def repository_tree(
    request: RepositoryRequest,
    service: GitHubDependency,
):
    """Retrieve the repository file tree."""

    metadata = await get_public_metadata(
        request.url,
        service,
    )

    return await service.get_file_tree(
        request.url,
        metadata.default_branch,
    )


@router.post(
    "/analyze",
    response_model=RepositoryAnalysis,
)
async def analyze_repository(
    request: RepositoryRequest,
    service: GitHubDependency,
):
    """Retrieve combined repository information."""

    metadata = await get_public_metadata(
        request.url,
        service,
    )

    languages, tree = await asyncio.gather(
        service.get_languages(request.url),
        service.get_file_tree(
            request.url,
            metadata.default_branch,
        ),
    )

    warnings = []

    if tree.truncated:
        warnings.append(
            "The repository file tree is incomplete. "
            "Some files may be missing from the analysis."
        )

    if metadata.archived:
        warnings.append("This repository is archived and may no longer be maintained.")

    if not languages.languages:
        warnings.append("No programming languages were detected.")

    return RepositoryAnalysis(
        metadata=metadata,
        languages=languages,
        tree=tree,
        warnings=warnings,
    )
