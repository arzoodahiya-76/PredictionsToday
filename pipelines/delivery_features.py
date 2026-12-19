import pandas as pd

from sqlalchemy import text

from backend.core.config import settings
from backend.database.connection import engine


OUTPUT_DIR = settings.processed_data_path / "ml"


NUMERIC_FEATURES = [
    "purchase_month",
    "purchase_weekday",
    "purchase_hour",
    "estimated_delivery_days",
    "item_rows",
    "seller_count",
    "merchandise_value",
    "freight_value"
]


CATEGORICAL_FEATURES = [
    "customer_state"
]


FEATURES = (
    NUMERIC_FEATURES + CATEGORICAL_FEATURES
)


TARGET = "late_delivery"


def load_delivery_data():

    query = text("""

        WITH item_summary AS (

            SELECT

                order_id,

                COUNT(*) AS item_rows,

                COUNT(DISTINCT seller_id)
                    AS seller_count,

                SUM(price)
                    AS merchandise_value,

                SUM(freight_value)
                    AS freight_value

            FROM order_items

            GROUP BY order_id
        )

        SELECT

            o.order_id,

            o.order_purchase_timestamp,

            o.order_estimated_delivery_date,

            o.order_delivered_customer_date,

            c.customer_state,

            i.item_rows,

            i.seller_count,

            i.merchandise_value,

            i.freight_value

        FROM orders o

        JOIN customers c

            ON o.customer_id = c.customer_id

        LEFT JOIN item_summary i

            ON o.order_id = i.order_id

        WHERE o.order_status = 'delivered'

        AND o.order_delivered_customer_date
            IS NOT NULL

        AND o.order_estimated_delivery_date
            IS NOT NULL

    """)

    with engine.connect() as connection:

        dataframe = pd.read_sql_query(
            query,
            connection
        )

    return dataframe


def create_features(dataframe):

    dataframe = dataframe.copy()

    date_columns = [
        "order_purchase_timestamp",
        "order_estimated_delivery_date",
        "order_delivered_customer_date"
    ]

    for column in date_columns:

        dataframe[column] = pd.to_datetime(
            dataframe[column],
            errors="coerce"
        )

    dataframe = dataframe.dropna(
        subset=date_columns
    ).copy()

    dataframe = dataframe[

        dataframe["order_delivered_customer_date"]

        >= dataframe["order_purchase_timestamp"]

    ].copy()

    purchase = dataframe[
        "order_purchase_timestamp"
    ]

    estimated = dataframe[
        "order_estimated_delivery_date"
    ]

    delivered = dataframe[
        "order_delivered_customer_date"
    ]

    dataframe["purchase_month"] = (
        purchase.dt.month
    )

    dataframe["purchase_weekday"] = (
        purchase.dt.dayofweek
    )

    dataframe["purchase_hour"] = (
        purchase.dt.hour
    )

    dataframe["estimated_delivery_days"] = (

        estimated.dt.normalize()

        - purchase.dt.normalize()

    ).dt.days

    dataframe[TARGET] = (

        delivered.dt.normalize()

        > estimated.dt.normalize()

    ).astype(int)

    dataframe = dataframe[

        dataframe["estimated_delivery_days"] >= 0

    ].copy()

    dataframe = dataframe.sort_values(
        "order_purchase_timestamp"
    )

    return dataframe


def split_data(dataframe):

    train_cutoff = pd.Timestamp("2018-04-01")

    validation_cutoff = pd.Timestamp("2018-07-01")

    test_end = pd.Timestamp("2018-09-01")

    purchase = dataframe[
        "order_purchase_timestamp"
    ]

    delivered = dataframe[
        "order_delivered_customer_date"
    ]

    train_data = dataframe[

        (purchase < train_cutoff)

        & (delivered < train_cutoff)

    ]

    validation_data = dataframe[

        (purchase >= train_cutoff)

        & (purchase < validation_cutoff)

        & (delivered < validation_cutoff)

    ]

    test_data = dataframe[

        (purchase >= validation_cutoff)

        & (purchase < test_end)

    ]

    return {
        "train": train_data,
        "validation": validation_data,
        "test": test_data
    }


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Loading historical delivery data...")

    dataframe = load_delivery_data()

    dataframe = create_features(dataframe)

    if dataframe["order_id"].duplicated().any():

        raise ValueError(
            "Duplicate order identifiers detected"
        )

    print(
        f"Eligible feature rows: {len(dataframe):,}"
    )

    splits = split_data(dataframe)

    export_columns = (
        ["order_id"] + FEATURES + [TARGET]
    )

    for name, split in splits.items():

        if split.empty:

            raise ValueError(
                f"{name} split is empty"
            )

        if split[TARGET].nunique() != 2:

            raise ValueError(
                f"{name} requires both target classes"
            )

        output_file = (
            OUTPUT_DIR
            / f"late_delivery_{name}.csv"
        )

        split[export_columns].to_csv(
            output_file,
            index=False
        )

        late_rate = (
            split[TARGET].mean() * 100
        )

        print(
            f"{name}: "
            f"{len(split):,} rows, "
            f"late rate: {late_rate:.2f}%"
        )

    print(
        "\nFEATURE ENGINEERING COMPLETED"
    )


if __name__ == "__main__":

    main()
