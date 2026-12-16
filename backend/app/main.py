from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings


app = FastAPI(
    title=settings.APP_NAME + " API",
    description="Intelligent Code Review and Risk Analysis Platform",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)


app.include_router(router, prefix="/api")


@app.get("/", tags=["System"])
def home():

    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to MergeMind API",
    }
