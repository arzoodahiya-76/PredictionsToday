import json

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from sqlalchemy import text

from backend.core.config import settings
from backend.database.connection import engine


OUTPUT_DIR = settings.processed_data_path / "eda"

sns.set_theme(
    style="whitegrid",
    palette=["#588675"]
)


def load_order_data():

    query = text("""

        WITH item_summary AS (

            SELECT
                order_id,
                COUNT(*) AS item_rows,
                SUM(price) AS merchandise_value,
                SUM(freight_value) AS freight_value

            FROM order_items

            GROUP BY order_id
        ),

        payment_summary AS (

            SELECT
                order_id,
                SUM(payment_value) AS payment_value

            FROM payments

            GROUP BY order_id
        ),

        review_summary AS (

            SELECT
                order_id,
                AVG(review_score) AS review_score

            FROM reviews

            GROUP BY order_id
        )

        SELECT

            o.order_id,
            c.customer_unique_id,
            c.customer_state,
            o.order_status,

            o.order_purchase_timestamp,
            o.order_delivered_customer_date,
            o.order_estimated_delivery_date,

            i.item_rows,
            i.merchandise_value,
            i.freight_value,

            p.payment_value,

            r.review_score

        FROM orders o

        JOIN customers c

            ON o.customer_id = c.customer_id

        LEFT JOIN item_summary i

            ON o.order_id = i.order_id

        LEFT JOIN payment_summary p

            ON o.order_id = p.order_id

        LEFT JOIN review_summary r

            ON o.order_id = r.order_id

    """)

    with engine.connect() as connection:

        dataframe = pd.read_sql_query(
            query,
            connection
        )

    return dataframe


def prepare_data(dataframe):

    date_columns = [
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for column in date_columns:

        dataframe[column] = pd.to_datetime(
            dataframe[column],
            errors="coerce"
        )

    dataframe["delivery_days"] = (

        dataframe[
            "order_delivered_customer_date"
        ]

        - dataframe[
            "order_purchase_timestamp"
        ]

    ).dt.total_seconds() / 86400

    valid_delivery = (

        dataframe["order_status"].eq("delivered")

        & dataframe["delivery_days"].ge(0)

    )

    dataframe["delivery_days"] = (
        dataframe["delivery_days"]
        .where(valid_delivery)
    )

    dataframe["purchase_month"] = (

        dataframe["order_purchase_timestamp"]

        .dt.to_period("M")

        .dt.to_timestamp()
    )

    return dataframe


def generate_statistics(dataframe):

    numeric_data = dataframe.select_dtypes(
        include="number"
    )

    statistics = numeric_data.describe().T

    statistics["variance"] = numeric_data.var()

    statistics["skewness"] = numeric_data.skew()

    statistics["iqr"] = (

        numeric_data.quantile(0.75)

        - numeric_data.quantile(0.25)
    )

    statistics.to_csv(
        OUTPUT_DIR / "descriptive_statistics.csv"
    )

    missing_report = pd.DataFrame({

        "missing_count":

            dataframe.isna().sum(),

        "missing_percentage":

            dataframe.isna().mean() * 100
    })

    missing_report.to_csv(
        OUTPUT_DIR / "missing_values.csv"
    )

    print("\nDESCRIPTIVE STATISTICS")

    print(statistics.round(2))


def plot_monthly_orders(dataframe):

    monthly_orders = (

        dataframe

        .dropna(
            subset=["order_purchase_timestamp"]
        )

        .set_index(
            "order_purchase_timestamp"
        )

        .resample("MS")

        .size()
    )

    plt.figure(figsize=(12, 5))

    plt.plot(
        monthly_orders.index,
        monthly_orders.values,
        color="#588675",
        marker="o"
    )

    plt.title("Historical Monthly Order Volume")

    plt.xlabel("Month")

    plt.ylabel("Orders")

    plt.xticks(rotation=45)

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "monthly_orders.png",
        dpi=150
    )

    plt.close()


def plot_order_status(dataframe):

    status_counts = (
        dataframe["order_status"]
        .value_counts()
    )

    plt.figure(figsize=(10, 5))

    sns.barplot(
        x=status_counts.values,
        y=status_counts.index,
        color="#588675"
    )

    plt.title("Order Status Distribution")

    plt.xlabel("Number of orders")

    plt.ylabel("Order status")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "order_status.png",
        dpi=150
    )

    plt.close()


def plot_order_values(dataframe):

    values = dataframe.loc[

        dataframe["order_status"].eq("delivered"),

        "merchandise_value"

    ].dropna()

    if values.empty:
        return

    upper_limit = np.percentile(values, 99)

    visible_values = values[
        values <= upper_limit
    ]

    plt.figure(figsize=(10, 5))

    sns.histplot(
        visible_values,
        bins=50,
        color="#588675"
    )

    plt.title(
        "Delivered Merchandise Values "
        "(up to 99th percentile)"
    )

    plt.xlabel("Merchandise value (BRL)")

    plt.ylabel("Number of orders")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "order_value_distribution.png",
        dpi=150
    )

    plt.close()


def plot_delivery_duration(dataframe):

    delivery_days = (
        dataframe["delivery_days"].dropna()
    )

    if delivery_days.empty:
        return

    plt.figure(figsize=(10, 5))

    sns.histplot(
        delivery_days,
        bins=50,
        color="#588675"
    )

    plt.title("Delivery Duration Distribution")

    plt.xlabel("Delivery duration in days")

    plt.ylabel("Number of orders")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "delivery_duration.png",
        dpi=150
    )

    plt.close()


def plot_correlations(dataframe):

    columns = [
        "item_rows",
        "merchandise_value",
        "freight_value",
        "payment_value",
        "review_score",
        "delivery_days"
    ]

    correlations = (
        dataframe[columns].corr()
    )

    correlations.to_csv(
        OUTPUT_DIR / "correlation_matrix.csv"
    )

    plt.figure(figsize=(10, 8))

    sns.heatmap(
        correlations,
        annot=True,
        fmt=".2f",
        cmap="BrBG",
        vmin=-1,
        vmax=1
    )

    plt.title("Commercial Feature Correlations")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "correlation_heatmap.png",
        dpi=150
    )

    plt.close()


def generate_summary(dataframe):

    delivered = dataframe[
        dataframe["order_status"].eq("delivered")
    ]

    values = (
        delivered["merchandise_value"]
        .dropna()
    )

    eligible = delivered.dropna(
        subset=[
            "delivery_days",
            "order_estimated_delivery_date"
        ]
    )

    late = (

        eligible[
            "order_delivered_customer_date"
        ].dt.normalize()

        > eligible[
            "order_estimated_delivery_date"
        ].dt.normalize()
    )

    summary = {

        "total_orders":
            int(len(dataframe)),

        "unique_customers":
            int(dataframe[
                "customer_unique_id"
            ].nunique()),

        "delivered_orders":
            int(len(delivered)),

        "delivery_success_percentage":
            round(
                len(delivered)
                / len(dataframe) * 100,
                2
            ),

        "mean_merchandise_value":
            round(float(values.mean()), 2)
            if not values.empty else None,

        "median_merchandise_value":
            round(float(values.median()), 2)
            if not values.empty else None,

        "average_delivery_days":
            round(
                float(
                    eligible["delivery_days"].mean()
                ),
                2
            )
            if not eligible.empty else None,

        "late_delivery_eligible_orders":
            int(len(eligible)),

        "late_delivery_percentage":
            round(float(late.mean() * 100), 2)
            if not eligible.empty else None
    }

    with (
        OUTPUT_DIR / "eda_summary.json"
    ).open("w", encoding="utf-8") as file:

        json.dump(
            summary,
            file,
            indent=4,
            allow_nan=False
        )

    print("\nEDA SUMMARY")

    print(
        json.dumps(
            summary,
            indent=4
        )
    )


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Loading order-level data...")

    dataframe = load_order_data()

    if dataframe.empty:
        raise RuntimeError("No order data found")

    if dataframe["order_id"].duplicated().any():
        raise RuntimeError(
            "Duplicate order identifiers detected"
        )

    print(
        f"Loaded {len(dataframe):,} orders"
    )

    dataframe = prepare_data(dataframe)

    generate_statistics(dataframe)

    plot_monthly_orders(dataframe)

    plot_order_status(dataframe)

    plot_order_values(dataframe)

    plot_delivery_duration(dataframe)

    plot_correlations(dataframe)

    generate_summary(dataframe)

    print("\nEDA COMPLETED SUCCESSFULLY")

    print(
        f"Reports saved to: {OUTPUT_DIR}"
    )


if __name__ == "__main__":

    main()
