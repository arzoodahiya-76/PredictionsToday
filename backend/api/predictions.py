import json
from functools import lru_cache

import joblib
import pandas as pd

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ConfigDict

from backend.core.config import settings

router = APIRouter(
    prefix="/api/ml",
    tags=["Machine Learning"]
)

MODEL_DIR = settings.processed_data_path / "models"


class DeliveryInput(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    purchase_month: int = Field(ge=1, le=12)
    purchase_weekday: int = Field(ge=0, le=6)
    purchase_hour: int = Field(ge=0, le=23)

    estimated_delivery_days: int = Field(ge=0)

    item_rows: int = Field(ge=1)
    seller_count: int = Field(ge=1)

    merchandise_value: float = Field(ge=0)
    freight_value: float = Field(ge=0)

    customer_state: str = Field(pattern=r"^[A-Z]{2}$")


@lru_cache(maxsize=1)
def load_model():

    path = MODEL_DIR / "selected_late_delivery.joblib"

    if not path.exists():
        raise HTTPException(
            status_code=503,
            detail="Trained model is unavailable."
        )

    return joblib.load(path)


@router.get("/report")
def get_model_report():

    path = MODEL_DIR / "model_comparison.json"

    if not path.exists():
        raise HTTPException(
            status_code=503,
            detail="Model report is unavailable."
        )

    report = json.loads(path.read_text())

    explanation_path = MODEL_DIR / "explainability.json"

    report["explainability"] = (
        json.loads(explanation_path.read_text())
        if explanation_path.exists()
        else None
    )

    return report


@router.post("/predict")
def predict_delivery(data: DeliveryInput):

    if data.seller_count > data.item_rows:
        raise HTTPException(
            status_code=422,
            detail="Seller count cannot exceed item count."
        )

    valid_states = set(
        "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB "
        "PR PE PI RJ RN RS RO RR SC SP SE TO".split()
    )

    if data.customer_state not in valid_states:
        raise HTTPException(
            status_code=422,
            detail="Invalid Brazilian state."
        )

    bundle = load_model()

    model = bundle["model"]
    threshold = bundle["threshold"]

    features = pd.DataFrame([data.model_dump()])
    features = features[bundle["features"]]

    score = float(model.predict_proba(features)[0][1])

    prediction = int(score >= threshold)

    return {
        "model": bundle["model_name"],
        "prediction": prediction,
        "classification": (
            "Potentially late"
            if prediction == 1
            else "Likely on time"
        ),
        "model_score": round(score, 4),
        "threshold": threshold
    }
