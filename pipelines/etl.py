import pandas as pd

from psycopg import sql
from sqlalchemy import text

from backend.database.connection import engine
from pipelines.dataset_schema import DATASET_SCHEMA
from pipelines.ingestion import dataset_loader


LOAD_ORDER = [
    "categories",
    "customers",
    "sellers",
    "products",
    "orders",
    "order_items",
    "payments",
    "reviews",
    "geolocation"
]

CHUNK_SIZE = 50000


def transform_dataframe(dataframe, dataset_name):

    dataframe = dataframe.copy()

    if dataset_name == "products":

        dataframe = dataframe.rename(
            columns={
                "product_name_lenght":
                    "product_name_length",

                "product_description_lenght":
                    "product_description_length"
            }
        )

        integer_columns = [
            "product_name_length",
            "product_description_length",
            "product_photos_qty"
        ]

        for column in integer_columns:

            dataframe[column] = (
                pd.to_numeric(
                    dataframe[column].replace("", pd.NA),
                    errors="raise"
                )
                .astype("Int64")
                .astype("string")
                .fillna("")
            )

    for column in dataframe.columns:

        if column.endswith("zip_code_prefix"):

            values = dataframe[column].str.strip()

            dataframe[column] = values.where(
                values.eq(""),
                values.str.zfill(5)
            )

    return dataframe


def load_dataset(connection, dataset_name):

    file_path = dataset_loader.get_file_path(
        dataset_name
    )

    required_columns = DATASET_SCHEMA[
        dataset_name
    ]["required_columns"]

    chunks = pd.read_csv(
        file_path,
        dtype=str,
        encoding="utf-8-sig",
        keep_default_na=False,
        chunksize=CHUNK_SIZE
    )

    loaded_rows = 0

    raw_connection = (
        connection.connection.driver_connection
    )

    with raw_connection.cursor() as cursor:

        for dataframe in chunks:

            dataframe = dataframe[required_columns]

            dataframe = transform_dataframe(
                dataframe,
                dataset_name
            )

            columns = sql.SQL(", ").join(
                sql.Identifier(column)
                for column in dataframe.columns
            )

            query = sql.SQL(
                "COPY {} ({}) FROM STDIN "
                "WITH (FORMAT CSV, FORCE_NULL ({}))"
            ).format(
                sql.Identifier(dataset_name),
                columns,
                columns
            )

            csv_data = dataframe.to_csv(
                index=False,
                header=False,
                na_rep=""
            )

            with cursor.copy(query) as copy:

                copy.write(csv_data)

            loaded_rows += len(dataframe)

            print(
                f"{dataset_name}: "
                f"{loaded_rows:,} rows loaded"
            )

    if loaded_rows == 0:

        raise ValueError(
            f"{dataset_name} contains no records"
        )

    return loaded_rows


def run_etl():

    results = {}

    with engine.begin() as connection:

        for table in LOAD_ORDER:

            count = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar_one()

            if count > 0:

                raise RuntimeError(
                    f"{table} already contains data. "
                    "Import stopped to avoid duplicates."
                )

        for dataset_name in LOAD_ORDER:

            print(
                f"\nProcessing: {dataset_name}"
            )

            results[dataset_name] = load_dataset(
                connection,
                dataset_name
            )

    print("\nETL COMPLETED SUCCESSFULLY")

    for name, count in results.items():

        print(
            f"{name}: {count:,} records"
        )

    print(
        f"\nTotal records: "
        f"{sum(results.values()):,}"
    )


if __name__ == "__main__":

    run_etl()
