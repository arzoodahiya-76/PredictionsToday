import json

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import f1_score

from xgboost import XGBClassifier

from backend.core.config import settings

from pipelines.delivery_features import (
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
    FEATURES,
    TARGET,
)

from machine_learning.train_late_delivery import (
    build_model,
    evaluate,
)


DATA_DIR = settings.processed_data_path / "ml"
MODEL_DIR = settings.processed_data_path / "models"


def load_split(split):

    file_path = DATA_DIR / f"late_delivery_{split}.csv"

    df = pd.read_csv(file_path)

    X = df[FEATURES]
    y = df[TARGET]

    return X, y


def build_tree_preprocessor():

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False
        ))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC_FEATURES),
        ("categorical", categorical_pipeline, CATEGORICAL_FEATURES)
    ])

    return preprocessor


def build_random_forest():

    classifier = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_leaf=20,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=2
    )

    model = Pipeline([
        ("preprocessor", build_tree_preprocessor()),
        ("classifier", classifier)
    ])

    return model


def build_xgboost(y_train):

    negative_count = int((y_train == 0).sum())
    positive_count = int((y_train == 1).sum())

    class_ratio = negative_count / positive_count

    classifier = XGBClassifier(
        n_estimators=250,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=class_ratio,
        eval_metric="logloss",
        tree_method="hist",
        random_state=42,
        n_jobs=2
    )

    model = Pipeline([
        ("preprocessor", build_tree_preprocessor()),
        ("classifier", classifier)
    ])

    return model


def find_best_threshold(y_true, scores):

    best_threshold = 0.5
    best_f1 = -1.0

    for threshold in np.arange(0.05, 1.0, 0.05):

        predictions = (scores >= threshold).astype(int)

        score = f1_score(
            y_true,
            predictions,
            zero_division=0
        )

        if score > best_f1:

            best_f1 = score
            best_threshold = float(threshold)

    return round(best_threshold, 2)


def main():

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    X_train, y_train = load_split("train")
    X_validation, y_validation = load_split("validation")

    print("Training samples:", len(X_train))
    print("Validation samples:", len(X_validation))

    print("\nTraining class distribution:")
    print(y_train.value_counts())

    models = {
        "Logistic Regression": build_model(),
        "Random Forest": build_random_forest(),
        "XGBoost": build_xgboost(y_train)
    }

    validation_results = []
    trained_models = {}

    for name, model in models.items():

        print(f"\nTraining: {name}")

        model.fit(X_train, y_train)

        scores = model.predict_proba(X_validation)[:, 1]

        threshold = find_best_threshold(
            y_validation,
            scores
        )

        predictions = (scores >= threshold).astype(int)

        metrics = evaluate(
            y_validation,
            predictions,
            scores
        )

        result = {
            "model": name,
            "threshold": threshold,
            **metrics
        }

        validation_results.append(result)

        trained_models[name] = {
            "model": model,
            "threshold": threshold,
            "features": FEATURES,
            "model_name": name
        }

        print("Validation F1:", round(metrics["f1"], 4))
        print(
            "Validation average precision:",
            round(metrics["average_precision"], 4)
        )
        print(
            "Validation ROC-AUC:",
            round(metrics["roc_auc"], 4)
        )

    comparison = pd.DataFrame(validation_results)

    comparison = comparison.sort_values(
        by=["average_precision", "f1"],
        ascending=False
    )

    comparison.to_csv(
        MODEL_DIR / "model_comparison.csv",
        index=False
    )

    print("\nMODEL COMPARISON")

    print(
        comparison[[
            "model",
            "threshold",
            "precision",
            "recall",
            "f1",
            "roc_auc",
            "average_precision"
        ]].round(4).to_string(index=False)
    )

    best_name = comparison.iloc[0]["model"]

    selected = trained_models[best_name]

    print("\nSelected model:", best_name)

    # The test dataset is loaded only after model selection.
    X_test, y_test = load_split("test")

    test_scores = selected["model"].predict_proba(X_test)[:, 1]

    test_predictions = (
        test_scores >= selected["threshold"]
    ).astype(int)

    test_metrics = evaluate(
        y_test,
        test_predictions,
        test_scores
    )

    baseline_predictions = np.zeros(len(y_test), dtype=int)
    baseline_scores = np.zeros(len(y_test))

    baseline_metrics = evaluate(
        y_test,
        baseline_predictions,
        baseline_scores
    )

    report = {
        "selected_model": best_name,
        "selection_metric": "validation_average_precision",
        "threshold": selected["threshold"],
        "training_samples": len(X_train),
        "validation_samples": len(X_validation),
        "testing_samples": len(X_test),
        "test_late_rate": float(y_test.mean()),
        "validation_results": validation_results,
        "selected_model_test": test_metrics,
        "baseline_test": baseline_metrics
    }

    with open(
        MODEL_DIR / "model_comparison.json",
        "w"
    ) as file:

        json.dump(report, file, indent=4, allow_nan=False)

    joblib.dump(
        selected,
        MODEL_DIR / "selected_late_delivery.joblib",
        compress=3
    )

    print("\nSELECTED MODEL TEST RESULTS")

    print(json.dumps(test_metrics, indent=4))

    print("\nMODEL COMPARISON COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
