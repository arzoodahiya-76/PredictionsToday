import pandas as pd

from pipelines.dataset_schema import DATASET_SCHEMA

from pipelines.ingestion import (
    DatasetLoader,
    DatasetError,
    dataset_loader
)


def profile_dataframe(
    dataframe: pd.DataFrame
) -> dict:

    row_count = int(
        dataframe.shape[0]
    )

    column_count = int(
        dataframe.shape[1]
    )

    missing_values = (
        dataframe.isna().sum()
    )

    total_missing = int(
        missing_values.sum()
    )

    total_cells = (
        row_count * column_count
    )

    missing_percentage = (
        round(
            total_missing / total_cells * 100,
            2
        )
        if total_cells > 0
        else 0.0
    )

    duplicate_rows = int(
        dataframe.duplicated().sum()
    )

    return {

        "rows": row_count,

        "columns": column_count,

        "column_names": (
            dataframe.columns.tolist()
        ),

        "data_types": {
            column: str(dtype)
            for column, dtype
            in dataframe.dtypes.items()
        },

        "total_missing_values": total_missing,

        "missing_percentage": missing_percentage,

        "missing_values_by_column": {
            column: int(count)
            for column, count
            in missing_values.items()
        },

        "duplicate_rows": duplicate_rows,

        "memory_usage_mb": round(
            dataframe.memory_usage(
                deep=True
            ).sum() / (1024 ** 2),
            2
        )
    }


def validate_all_datasets(
    loader: DatasetLoader = dataset_loader
) -> dict:

    results = {}

    valid_count = 0

    for dataset_name in DATASET_SCHEMA:

        try:

            dataframe = loader.load_dataset(
                dataset_name
            )

            results[dataset_name] = {
                "status": "valid",
                "profile": profile_dataframe(
                    dataframe
                )
            }

            valid_count += 1

        except DatasetError as exc:

            results[dataset_name] = {
                "status": "invalid",
                "error": str(exc)
            }

    return {

        "status": (
            "passed"
            if valid_count == len(DATASET_SCHEMA)
            else "failed"
        ),

        "total_datasets": len(DATASET_SCHEMA),

        "valid_datasets": valid_count,

        "invalid_datasets": (
            len(DATASET_SCHEMA) - valid_count
        ),

        "datasets": results
    }