from fastapi import APIRouter

from backend.core.config import settings

from pipelines.dataset_schema import DATASET_SCHEMA


router = APIRouter(
    prefix="/api",
    tags=["System"]
)


@router.get("/health")
def health_check():

    available_files = sum(

        (
            settings.raw_data_path
            / schema["filename"]
        ).is_file()

        for schema in DATASET_SCHEMA.values()
    )

    return {

        "status": "healthy",

        "application": settings.app_name,

        "version": settings.app_version,

        "environment": settings.app_env,

        "data_source": settings.data_source,

        "expected_datasets": len(
            DATASET_SCHEMA
        ),

        "available_datasets": available_files,

        "datasets_ready": (
            available_files == len(DATASET_SCHEMA)
        )
    }