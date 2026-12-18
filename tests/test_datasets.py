import pandas as pd
import pytest

from pipelines.dataset_schema import (
    DATASET_SCHEMA
)

from pipelines.ingestion import (
    DatasetLoader,
    DatasetNotFoundError,
    DatasetSchemaError
)

from pipelines.validation import (
    profile_dataframe,
    validate_all_datasets
)


def test_schema_contains_nine_datasets():

    assert len(DATASET_SCHEMA) == 9


def test_missing_dataset(tmp_path):

    loader = DatasetLoader(tmp_path)

    with pytest.raises(
        DatasetNotFoundError
    ):

        loader.load_dataset("orders")


def test_invalid_schema(tmp_path):

    dataframe = pd.DataFrame({

        "incorrect_column": [1, 2, 3]

    })

    dataframe.to_csv(

        tmp_path
        / "olist_orders_dataset.csv",

        index=False
    )

    loader = DatasetLoader(tmp_path)

    with pytest.raises(
        DatasetSchemaError
    ):

        loader.load_dataset("orders")


def test_valid_dataset(tmp_path):

    required_columns = DATASET_SCHEMA[
        "orders"
    ]["required_columns"]

    dataframe = pd.DataFrame({

        column: ["sample_value"]

        for column in required_columns
    })

    dataframe.to_csv(

        tmp_path
        / "olist_orders_dataset.csv",

        index=False
    )

    loader = DatasetLoader(tmp_path)

    result = loader.load_dataset("orders")

    assert result.shape == (1, 8)


def test_dataframe_profile():

    dataframe = pd.DataFrame({

        "id": [1, 2, 2],

        "price": [100, None, None]
    })

    profile = profile_dataframe(
        dataframe
    )

    assert profile["rows"] == 3

    assert profile["columns"] == 2

    assert (
        profile["total_missing_values"] == 2
    )

    assert (
        profile["duplicate_rows"] == 1
    )

    assert (
        profile["missing_percentage"] == 33.33
    )


def test_validation_missing_files(tmp_path):

    loader = DatasetLoader(tmp_path)

    report = validate_all_datasets(loader)

    assert report["status"] == "failed"

    assert report["valid_datasets"] == 0

    assert report["invalid_datasets"] == 9