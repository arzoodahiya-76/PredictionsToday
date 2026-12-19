import json

import joblib
import numpy as np
import pandas as pd
import shap
import mlflow

from backend.core.config import settings

BASE_DIR = settings.processed_data_path
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "ml"

report = json.loads(
    (MODEL_DIR / "model_comparison.json").read_text()
)

bundle = joblib.load(
    MODEL_DIR / "selected_late_delivery.joblib"
)

model = bundle["model"]
features = bundle["features"]


# SHAP EXPLAINABILITY

train = pd.read_csv(
    DATA_DIR / "late_delivery_train.csv"
)

validation = pd.read_csv(
    DATA_DIR / "late_delivery_validation.csv"
)

background = train[features].sample(
    n=50,
    random_state=42
)

examples = validation[features].sample(
    n=30,
    random_state=42
)

preprocessor = model[:-1]
classifier = model.steps[-1][1]

background = preprocessor.transform(background)
examples = preprocessor.transform(examples)

if hasattr(background, "toarray"):
    background = background.toarray()

if hasattr(examples, "toarray"):
    examples = examples.toarray()

feature_names = (
    preprocessor.get_feature_names_out().tolist()
)


def predict_scores(data):
    return classifier.predict_proba(data)[:, 1]


print("Generating SHAP explanations...")

explainer = shap.Explainer(
    predict_scores,
    background,
    algorithm="permutation",
    feature_names=feature_names
)

explanation = explainer(
    examples,
    max_evals=3 * (2 * examples.shape[1] + 1)
)

importance = np.abs(
    explanation.values
).mean(axis=0)

results = [
    {
        "feature": name,
        "mean_abs_shap": float(value)
    }
    for name, value in zip(feature_names, importance)
]

results.sort(
    key=lambda item: item["mean_abs_shap"],
    reverse=True
)

explainability = {
    "model": bundle["model_name"],
    "sample_size": len(examples),
    "features": results[:10]
}

with open(
    MODEL_DIR / "explainability.json",
    "w"
) as file:

    json.dump(explainability, file, indent=4)


# MLFLOW EXPERIMENT TRACKING

tracking_dir = MODEL_DIR / "mlflow"
tracking_dir.mkdir(parents=True, exist_ok=True)

database = (tracking_dir / "mlflow.db").resolve()

mlflow.set_tracking_uri(f"sqlite:///{database}")

experiment_name = "PredictionsToday"

if mlflow.get_experiment_by_name(experiment_name) is None:

    mlflow.create_experiment(
        experiment_name,
        artifact_location=(
            tracking_dir / "artifacts"
        ).resolve().as_uri()
    )

mlflow.set_experiment(experiment_name)

for result in report["validation_results"]:

    with mlflow.start_run(run_name=result["model"]):

        mlflow.log_param("model", result["model"])
        mlflow.log_param("threshold", result["threshold"])

        for key, value in result.items():

            if isinstance(value, (int, float)):
                if key != "threshold":
                    mlflow.log_metric(
                        f"validation_{key}",
                        value
                    )

        if result["model"] == report["selected_model"]:

            for key, value in report[
                "selected_model_test"
            ].items():

                if isinstance(value, (int, float)):
                    mlflow.log_metric(
                        f"test_{key}",
                        value
                    )

            mlflow.log_artifact(
                str(MODEL_DIR / "explainability.json")
            )

            mlflow.log_artifact(
                str(MODEL_DIR / "selected_late_delivery.joblib")
            )

        print("MLflow run recorded:", result["model"])

print("\nSHAP AND MLFLOW COMPLETED")
print("Tracking database:", database)
