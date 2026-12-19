import json

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.preprocessing import (
    StandardScaler,
    OneHotEncoder
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix
)

from backend.core.config import settings

from pipelines.delivery_features import (
    FEATURES,
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
    TARGET
)


DATA_DIR = settings.processed_data_path / "ml"

MODEL_DIR = settings.processed_data_path / "models"


def load_split(name):

    dataframe = pd.read_csv(

        DATA_DIR / f"late_delivery_{name}.csv"
    )

    return (
        dataframe[FEATURES],
        dataframe[TARGET]
    )


def build_model():

    numeric_pipeline = Pipeline([

        (
            "imputer",
            SimpleImputer(strategy="median")
        ),

        (
            "scaler",
            StandardScaler()
        )
    ])

    categorical_pipeline = Pipeline([

        (
            "imputer",
            SimpleImputer(
                strategy="most_frequent"
            )
        ),

        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        )
    ])

    preprocessor = ColumnTransformer([

        (
            "numeric",
            numeric_pipeline,
            NUMERIC_FEATURES
        ),

        (
            "categorical",
            categorical_pipeline,
            CATEGORICAL_FEATURES
        )
    ])

    model = Pipeline([

        (
            "preprocessor",
            preprocessor
        ),

        (
            "classifier",

            LogisticRegression(

                max_iter=1000,

                class_weight="balanced",

                random_state=42
            )
        )
    ])

    return model


def evaluate(y_true, predictions, scores):

    return {

        "accuracy":
            float(
                accuracy_score(
                    y_true,
                    predictions
                )
            ),

        "precision":
            float(
                precision_score(
                    y_true,
                    predictions,
                    zero_division=0
                )
            ),

        "recall":
            float(
                recall_score(
                    y_true,
                    predictions,
                    zero_division=0
                )
            ),

        "f1":
            float(
                f1_score(
                    y_true,
                    predictions,
                    zero_division=0
                )
            ),

        "balanced_accuracy":
            float(
                balanced_accuracy_score(
                    y_true,
                    predictions
                )
            ),

        "roc_auc":
            float(
                roc_auc_score(
                    y_true,
                    scores
                )
            ),

        "average_precision":
            float(
                average_precision_score(
                    y_true,
                    scores
                )
            ),

        "confusion_matrix":
            confusion_matrix(
                y_true,
                predictions,
                labels=[0, 1]
            ).tolist()
    }


def select_threshold(y_validation, scores):

    best_threshold = 0.5

    best_f1 = -1

    for threshold in np.arange(
        0.05,
        1.0,
        0.05
    ):

        predictions = (
            scores >= threshold
        ).astype(int)

        score = f1_score(

            y_validation,

            predictions,

            zero_division=0
        )

        if score > best_f1:

            best_f1 = score

            best_threshold = float(
                threshold
            )

    return best_threshold


def main():

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    X_train, y_train = load_split("train")

    X_val, y_val = load_split("validation")

    X_test, y_test = load_split("test")

    print(
        f"Training samples: {len(X_train):,}"
    )

    print(
        f"Validation samples: {len(X_val):,}"
    )

    print(
        f"Testing samples: {len(X_test):,}"
    )

    model = build_model()

    print("\nTraining Logistic Regression...")

    model.fit(
        X_train,
        y_train
    )

    validation_scores = (
        model.predict_proba(X_val)[:, 1]
    )

    threshold = select_threshold(
        y_val,
        validation_scores
    )

    validation_predictions = (

        validation_scores >= threshold

    ).astype(int)

    test_scores = (
        model.predict_proba(X_test)[:, 1]
    )

    test_predictions = (

        test_scores >= threshold

    ).astype(int)

    baseline_predictions = np.zeros(
        len(y_test),
        dtype=int
    )

    baseline_scores = np.zeros(
        len(y_test)
    )

    results = {

        "model": "Logistic Regression",

        "training_samples":
            int(len(X_train)),

        "validation_samples":
            int(len(X_val)),

        "testing_samples":
            int(len(X_test)),

        "threshold":
            round(threshold, 4),

        "test_late_rate":
            float(y_test.mean()),

        "baseline":

            evaluate(
                y_test,
                baseline_predictions,
                baseline_scores
            ),

        "validation":

            evaluate(
                y_val,
                validation_predictions,
                validation_scores
            ),

        "logistic_regression_test":

            evaluate(
                y_test,
                test_predictions,
                test_scores
            )
    }

    joblib.dump(

        {
            "model": model,
            "threshold": threshold,
            "features": FEATURES
        },

        MODEL_DIR / "late_delivery_logistic.joblib"
    )

    with (

        MODEL_DIR / "late_delivery_metrics.json"

    ).open("w", encoding="utf-8") as file:

        json.dump(
            results,
            file,
            indent=4,
            allow_nan=False
        )

    print("\nMODEL EVALUATION")

    print(
        json.dumps(
            results,
            indent=4
        )
    )

    print("\nMODEL SAVED SUCCESSFULLY")


if __name__ == "__main__":

    main()
