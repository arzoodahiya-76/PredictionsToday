import logging
from pathlib import Path

import pandas as pd

from backend.core.config import settings

from pipelines.dataset_schema import DATASET_SCHEMA


logger = logging.getLogger(__name__)


class DatasetError(Exception):
    """Base exception for dataset errors."""


class DatasetNotFoundError(DatasetError):
    """Required dataset file is missing."""


class DatasetSchemaError(DatasetError):
    """Dataset structure is invalid."""


class DatasetReadError(DatasetError):
    """Dataset could not be parsed."""


class DatasetLoader:

    def __init__(
        self,
        data_dir: Path | None = None
    ):

        self.data_dir = (
            Path(data_dir)
            if data_dir is not None
            else settings.raw_data_path
        )

    def get_file_path(
        self,
        dataset_name: str
    ) -> Path:

        if dataset_name not in DATASET_SCHEMA:

            raise DatasetNotFoundError(
                f"Unknown dataset: {dataset_name}"
            )

        filename = DATASET_SCHEMA[
            dataset_name
        ]["filename"]

        return self.data_dir / filename

    def load_dataset(
        self,
        dataset_name: str
    ) -> pd.DataFrame:

        file_path = self.get_file_path(
            dataset_name
        )

        if not file_path.is_file():

            raise DatasetNotFoundError(
                f"Missing file: {file_path.name}"
            )

        logger.info(
            "Loading dataset: %s",
            dataset_name
        )

        try:

            dataframe = pd.read_csv(
                file_path,
                encoding="utf-8-sig",
                low_memory=False
            )

        except (
            OSError,
            UnicodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError
        ) as exc:

            raise DatasetReadError(
                f"Unable to read {file_path.name}: "
                f"{type(exc).__name__}"
            ) from exc

        required_columns = DATASET_SCHEMA[
            dataset_name
        ]["required_columns"]

        missing_columns = (
            set(required_columns)
            - set(dataframe.columns)
        )

        if missing_columns:

            raise DatasetSchemaError(
                f"{dataset_name} is missing columns: "
                f"{sorted(missing_columns)}"
            )

        if dataframe.empty:

            raise DatasetSchemaError(
                f"{dataset_name} contains no records."
            )

        logger.info(
            "Loaded %s: %s rows, %s columns",
            dataset_name,
            dataframe.shape[0],
            dataframe.shape[1]
        )

        return dataframe

    def load_all(
        self
    ) -> dict[str, pd.DataFrame]:

        datasets = {}

        for dataset_name in DATASET_SCHEMA:

            datasets[dataset_name] = (
                self.load_dataset(dataset_name)
            )

        return datasets


dataset_loader = DatasetLoader()