import pandas as pd

from fastapi import APIRouter, HTTPException

from pipelines.ingestion import (
    dataset_loader,
    DatasetError
)


router = APIRouter(
    prefix="/api/analytics",
    tags=["Analytics"]
)


@router.get("/orders")
def get_order_analytics():

    try:
        orders = dataset_loader.load_dataset(
            "orders"
        )

    except DatasetError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from None

    orders["order_purchase_timestamp"] = (
        pd.to_datetime(
            orders["order_purchase_timestamp"],
            errors="coerce"
        )
    )

    monthly_orders = (
        orders
        .dropna(
            subset=["order_purchase_timestamp"]
        )
        .set_index("order_purchase_timestamp")
        .resample("MS")
        .size()
    )

    records = []

    for month, count in monthly_orders.items():

        records.append({
            "month": month.strftime("%b %Y"),
            "orders": int(count)
        })

    return {
        "total_orders": len(orders),
        "monthly_orders": records
    }