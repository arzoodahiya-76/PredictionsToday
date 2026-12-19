from fastapi import FastAPI

from backend.api.health import router as health_router
from backend.api.datasets import router as datasets_router
from backend.api.analytics import router as analytics_router
from backend.api.database import router as database_router

from backend.core.config import settings

from backend.core.logging_config import configure_logging


configure_logging()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Machine learning powered predictive "
        "commerce intelligence platform using "
        "the Olist Brazilian E-Commerce dataset."
    )
)


app.include_router(health_router)

app.include_router(datasets_router)

app.include_router(analytics_router)

app.include_router(database_router)


@app.get("/")
def root():

    return {

        "application": settings.app_name,

        "message": "PredictionsToday API is running",

        "data_source": settings.data_source,

        "documentation": "/docs"
    }

from backend.api import predictions

app.include_router(predictions.router)
