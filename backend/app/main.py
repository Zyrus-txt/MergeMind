from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.repository import router as repository_router
from app.api.routes import router
from app.core.config import settings
from app.core.exceptions import GitHubAPIError

app = FastAPI(
    title=settings.APP_NAME + " API",
    description="Intelligent Code Review and Risk Analysis Platform",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

app.include_router(router, prefix="/api")

app.include_router(repository_router, prefix="/api")


@app.exception_handler(GitHubAPIError)
async def github_exception_handler(
    request: Request,
    exc: GitHubAPIError,
):
    headers = {}

    content = {
        "success": False,
        "error": {
            "type": type(exc).__name__,
            "message": exc.message,
        },
    }

    if exc.retry_after is not None:
        headers["Retry-After"] = str(exc.retry_after)
        content["error"]["retry_after"] = exc.retry_after

    return JSONResponse(
        status_code=exc.status_code,
        content=content,
        headers=headers,
    )


@app.get("/", tags=["System"])
def home():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to MergeMind API",
    }
