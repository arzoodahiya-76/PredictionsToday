from fastapi import APIRouter, HTTPException

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.database.connection import engine


router = APIRouter(
    prefix="/api/analytics",
    tags=["Analytics"]
)


@router.get("/orders")
def get_order_analytics():

    query = text("""

        WITH monthly AS (

            SELECT

                DATE_TRUNC(
                    'month',
                    order_purchase_timestamp
                ) AS month_start,

                COUNT(*) AS orders

            FROM orders

            GROUP BY 1
        ),

        months AS (

            SELECT GENERATE_SERIES(

                MIN(month_start),

                MAX(month_start),

                INTERVAL '1 month'

            ) AS month_start

            FROM monthly
        )

        SELECT

            TO_CHAR(
                months.month_start,
                'Mon YYYY'
            ) AS month,

            COALESCE(
                monthly.orders,
                0
            ) AS orders

        FROM months

        LEFT JOIN monthly

            ON months.month_start =
               monthly.month_start

        ORDER BY months.month_start

    """)

    try:

        with engine.connect() as connection:

            result = connection.execute(
                query
            ).mappings().all()

        monthly_orders = [

            {
                "month": row["month"],
                "orders": int(row["orders"])
            }

            for row in result
        ]

        total_orders = sum(
            row["orders"]
            for row in monthly_orders
        )

        if total_orders == 0:

            raise HTTPException(
                status_code=503,
                detail="No imported order records found"
            )

        return {
            "total_orders": total_orders,
            "monthly_orders": monthly_orders
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Order analytics unavailable"
        ) from None


@router.get("/summary")
def get_commerce_summary():

    query = text("""

        WITH order_summary AS (

            SELECT

                COUNT(*) AS total_orders,

                COUNT(*) FILTER (

                    WHERE order_status = 'delivered'

                ) AS delivered_orders

            FROM orders
        ),

        sales_summary AS (

            SELECT

                COALESCE(
                    SUM(oi.price),
                    0
                ) AS merchandise_value,

                COALESCE(
                    SUM(oi.freight_value),
                    0
                ) AS freight_value

            FROM order_items oi

            JOIN orders o

                ON oi.order_id = o.order_id

            WHERE o.order_status = 'delivered'
        )

        SELECT

            os.total_orders,

            os.delivered_orders,

            (
                SELECT COUNT(
                    DISTINCT customer_unique_id
                )
                FROM customers
            ) AS unique_customers,

            (
                SELECT COUNT(*)
                FROM products
            ) AS total_products,

            (
                SELECT COUNT(*)
                FROM sellers
            ) AS total_sellers,

            ss.merchandise_value,

            ss.freight_value

        FROM order_summary os

        CROSS JOIN sales_summary ss

    """)

    try:

        with engine.connect() as connection:

            result = connection.execute(
                query
            ).mappings().one()

        if result["total_orders"] == 0:

            raise HTTPException(
                status_code=503,
                detail="No imported order records found"
            )

        return {

            "total_orders":
                result["total_orders"],

            "delivered_orders":
                result["delivered_orders"],

            "unique_customers":
                result["unique_customers"],

            "total_products":
                result["total_products"],

            "total_sellers":
                result["total_sellers"],

            "delivered_merchandise_value_brl":
                format(
                    result["merchandise_value"],
                    ".2f"
                ),

            "delivered_freight_value_brl":
                format(
                    result["freight_value"],
                    ".2f"
                ),

            "currency": "BRL"
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Commerce summary unavailable"
        ) from None
