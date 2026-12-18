import json

from backend.core.config import settings

from backend.core.logging_config import (
    configure_logging
)

from pipelines.validation import (
    validate_all_datasets
)


def main():

    configure_logging()

    report = validate_all_datasets()

    output_dir = settings.processed_data_path

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        output_dir / "data_quality_report.json"
    )

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nDATA VALIDATION COMPLETE")

    print(
        "Status:",
        report["status"]
    )

    print(
        "Total datasets:",
        report["total_datasets"]
    )

    print(
        "Valid datasets:",
        report["valid_datasets"]
    )

    print(
        "Invalid datasets:",
        report["invalid_datasets"]
    )

    print(
        "Report saved to:",
        output_file
    )

    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()