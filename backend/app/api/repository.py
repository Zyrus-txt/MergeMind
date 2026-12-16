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
    """Provide the GitHub service as a dependency."""
    return GitHubService()


GitHubDependency = Annotated[
    GitHubService,
    Depends(get_github_service),
]


async def get_public_metadata(
    url: str,
    service: GitHubService,
) -> RepositoryMetadata:
    """Restrict this API to public repositories."""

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

    return RepositoryAnalysis(
        metadata=metadata,
        languages=languages,
        tree=tree,
    )
