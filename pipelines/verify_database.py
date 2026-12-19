import csv

from sqlalchemy import text

from backend.database.connection import engine
from pipelines.dataset_schema import DATASET_SCHEMA
from pipelines.ingestion import dataset_loader


def count_csv_rows(file_path):

    with file_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)

        next(reader, None)

        return sum(1 for row in reader if row)


def verify_database():

    all_passed = True
    total_csv_records = 0
    total_db_records = 0

    with engine.connect() as connection:

        for table in DATASET_SCHEMA:

            file_path = dataset_loader.get_file_path(
                table
            )

            csv_count = count_csv_rows(file_path)

            db_count = connection.execute(
                text(
                    f"SELECT COUNT(*) FROM {table}"
                )
            ).scalar_one()

            passed = csv_count == db_count

            if not passed:
                all_passed = False

            total_csv_records += csv_count
            total_db_records += db_count

            print(
                f"{table:15} "
                f"CSV={csv_count:>10,} "
                f"DB={db_count:>10,} "
                f"{'PASS' if passed else 'FAIL'}"
            )

    print("\nVERIFICATION SUMMARY")

    print(
        f"CSV records: {total_csv_records:,}"
    )

    print(
        f"Database records: {total_db_records:,}"
    )

    if not all_passed:

        raise SystemExit(
            "Database verification failed"
        )

    print(
        "All nine database tables verified successfully."
    )


if __name__ == "__main__":

    verify_database()
