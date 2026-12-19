from fastapi import APIRouter, HTTPException

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.core.config import settings
from backend.database.connection import engine
from pipelines.dataset_schema import DATASET_SCHEMA


router = APIRouter(
    prefix="/api/database",
    tags=["Database"]
)


@router.get("/status")
def database_status():

    try:

        with engine.connect() as connection:

            connection.execute(
                text("SELECT 1")
            )

        return {
            "status": "connected",
            "database": settings.postgres_db,
            "engine": "PostgreSQL"
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable"
        ) from None


@router.get("/counts")
def database_counts():

    try:

        tables = []

        with engine.connect() as connection:

            for table in DATASET_SCHEMA:

                count = connection.execute(
                    text(
                        f"SELECT COUNT(*) FROM {table}"
                    )
                ).scalar_one()

                tables.append({
                    "table": table,
                    "records": int(count)
                })

        total_records = sum(
            item["records"]
            for item in tables
        )

        return {
            "total_tables": len(tables),
            "total_records": total_records,
            "tables": tables
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve database counts"
        ) from None
