from fastapi import APIRouter

from app.core.config import settings


router = APIRouter()


@router.get("/health", tags=["System"])
def health_check():

    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@router.get("/features", tags=["System"])
def get_features():

    return {
        "features": [
            "GitHub Repository Analysis",
            "Bug Detection",
            "Security Analysis",
            "Code Complexity Analysis",
            "Dependency Analysis",
            "Risk Scoring",
        ]
    }
