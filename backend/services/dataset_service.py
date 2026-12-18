from pipelines.dataset_schema import DATASET_SCHEMA

from pipelines.ingestion import dataset_loader

from pipelines.validation import (
    profile_dataframe,
    validate_all_datasets
)


class DatasetService:

    def list_datasets(self) -> dict:

        datasets = []

        for name, schema in DATASET_SCHEMA.items():

            file_path = (
                dataset_loader.get_file_path(name)
            )

            exists = file_path.is_file()

            datasets.append({

                "name": name,

                "filename": schema["filename"],

                "available": exists,

                "file_size_mb": (
                    round(
                        file_path.stat().st_size
                        / (1024 ** 2),
                        2
                    )
                    if exists
                    else None
                )
            })

        return {

            "total_datasets": len(datasets),

            "datasets": datasets
        }

    def get_dataset_profile(
        self,
        dataset_name: str
    ) -> dict:

        dataframe = dataset_loader.load_dataset(
            dataset_name
        )

        return {

            "dataset": dataset_name,

            "profile": profile_dataframe(
                dataframe
            )
        }

    def get_validation_report(self) -> dict:

        return validate_all_datasets()


dataset_service = DatasetService()