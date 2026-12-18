from fastapi import APIRouter, HTTPException

from backend.services.dataset_service import (
    dataset_service
)

from pipelines.ingestion import (
    DatasetNotFoundError,
    DatasetSchemaError,
    DatasetReadError
)


router = APIRouter(
    prefix="/api/datasets",
    tags=["Datasets"]
)


@router.get("")
def list_datasets():

    return dataset_service.list_datasets()


@router.get("/validate")
def validate_datasets():

    return (
        dataset_service.get_validation_report()
    )


@router.get("/{dataset_name}/profile")
def get_dataset_profile(
    dataset_name: str
):

    try:

        return (
            dataset_service.get_dataset_profile(
                dataset_name
            )
        )

    except DatasetNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from None

    except (
        DatasetSchemaError,
        DatasetReadError
    ) as exc:

        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from None