
"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
Machine Learning-Based Delivery Risk Prediction
Version 2.0

Models:
1. Logistic Regression
2. Random Forest Classifier
"""

import json
import re
import time
from pathlib import Path

import joblib
import pandas as pd
import numpy as np

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (
    OneHotEncoder,
    StandardScaler
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    brier_score_loss
)


# =====================================================
# PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports" / "ml"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42

TARGET = "late_delivery_risk"

CATEGORICAL_FEATURES = [
    "shipping_mode",
    "category_name"
]

NUMERICAL_FEATURES = [
    "order_item_quantity"
]

FEATURES = (
    CATEGORICAL_FEATURES
    + NUMERICAL_FEATURES
)

REQUIRED_COLUMNS = [
    "order_id",
    "order_date_dateorders",
    TARGET
] + FEATURES


# =====================================================
# COLUMN STANDARDIZATION
# =====================================================

def normalize_column(column):

    column = column.strip().lower()

    column = re.sub(
        r"[^a-z0-9]+",
        "_",
        column
    )

    return column.strip("_")


# =====================================================
# DATASET LOADING
# =====================================================

def load_dataset():

    print("\nSearching for historical dataset...")

    csv_files = sorted(DATA_DIR.rglob("*.csv"))

    for file in csv_files:

        try:

            df = pd.read_csv(
                file,
                encoding="latin1",
                low_memory=False
            )

            df.columns = [
                normalize_column(col)
                for col in df.columns
            ]

            aliases = {
                "order_date": "order_date_dateorders",
                "order_date_date_orders":
                    "order_date_dateorders",
                "category": "category_name",
                "quantity": "order_item_quantity"
            }

            for old, new in aliases.items():

                if old in df.columns and new not in df.columns:

                    df = df.rename(
                        columns={old: new}
                    )

            if all(
                col in df.columns
                for col in REQUIRED_COLUMNS
            ):

                print(f"Dataset found: {file.name}")
                print(f"Original rows: {len(df):,}")

                return df

        except Exception:

            continue

    raise FileNotFoundError(
        "No compatible DataCo dataset found. "
        "Run ml.inspect_dataset and verify columns."
    )


# =====================================================
# DATA PREPROCESSING
# =====================================================

def prepare_dataset(df):

    print("\nPreparing historical training data...")

    # Exclude cancelled orders when status is available.

    if "order_status" in df.columns:

        df = df[
            ~df["order_status"]
            .astype(str)
            .str.upper()
            .str.strip()
            .isin(["CANCELED", "CANCELLED"])
        ].copy()

    df = df[REQUIRED_COLUMNS].copy()

    df[TARGET] = pd.to_numeric(
        df[TARGET],
        errors="coerce"
    )

    df["order_date_dateorders"] = pd.to_datetime(
        df["order_date_dateorders"],
        errors="coerce"
    )

    for col in NUMERICAL_FEATURES:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    for col in CATEGORICAL_FEATURES:

        df[col] = (
            df[col]
            .astype("object")
            .where(df[col].notna(), np.nan)
        )

    df = df.dropna(
        subset=[
            TARGET,
            "order_id",
            "order_date_dateorders"
        ]
    )

    df = df[
        df[TARGET].isin([0, 1])
    ].copy()

    df[TARGET] = df[TARGET].astype(int)

    df = df.sort_values(
        "order_date_dateorders"
    ).reset_index(drop=True)

    print(f"Prepared rows: {len(df):,}")

    print("\nTarget distribution:")

    print(
        df[TARGET]
        .value_counts()
        .rename({
            0: "Not Late",
            1: "Late Delivery"
        })
    )

    return df


# =====================================================
# CHRONOLOGICAL DATA SPLIT
# =====================================================

def split_dataset(df):

    order_dates = (
        df.groupby("order_id")[
            "order_date_dateorders"
        ]
        .min()
        .sort_values()
    )

    if len(order_dates) < 20:

        raise ValueError(
            "Insufficient historical orders."
        )

    train_cutoff = order_dates.iloc[
        int(len(order_dates) * 0.60)
    ]

    test_cutoff = order_dates.iloc[
        int(len(order_dates) * 0.80)
    ]

    train_ids = order_dates[
        order_dates < train_cutoff
    ].index

    validation_ids = order_dates[
        (order_dates >= train_cutoff)
        & (order_dates < test_cutoff)
    ].index

    test_ids = order_dates[
        order_dates >= test_cutoff
    ].index

    train = df[
        df["order_id"].isin(train_ids)
    ]

    validation = df[
        df["order_id"].isin(validation_ids)
    ]

    test = df[
        df["order_id"].isin(test_ids)
    ]

    for name, partition in [
        ("Training", train),
        ("Validation", validation),
        ("Testing", test)
    ]:

        if partition.empty:

            raise ValueError(
                f"{name} dataset is empty."
            )

        if partition[TARGET].nunique() < 2:

            raise ValueError(
                f"{name} dataset lacks both classes."
            )

        print(
            f"{name}: {len(partition):,} rows | "
            f"{partition['order_id'].nunique():,} orders"
        )

    return (
        train[FEATURES],
        train[TARGET],
        validation[FEATURES],
        validation[TARGET],
        test[FEATURES],
        test[TARGET]
    )


# =====================================================
# PREPROCESSING PIPELINE
# =====================================================

def build_preprocessor():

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

    return ColumnTransformer([
        (
            "numeric",
            numeric_pipeline,
            NUMERICAL_FEATURES
        ),
        (
            "categorical",
            categorical_pipeline,
            CATEGORICAL_FEATURES
        )
    ])


# =====================================================
# MODEL EVALUATION
# =====================================================

def evaluate_model(
    name,
    model,
    X,
    y
):

    predictions = model.predict(X)

    probabilities = model.predict_proba(X)[:, 1]

    return {
        "model": name,

        "accuracy": float(
            accuracy_score(y, predictions)
        ),

        "precision": float(
            precision_score(
                y,
                predictions,
                zero_division=0
            )
        ),

        "recall": float(
            recall_score(
                y,
                predictions,
                zero_division=0
            )
        ),

        "f1_score": float(
            f1_score(
                y,
                predictions,
                zero_division=0
            )
        ),

        "roc_auc": float(
            roc_auc_score(y, probabilities)
        ),

        "brier_score": float(
            brier_score_loss(y, probabilities)
        )
    }


# =====================================================
# MODEL TRAINING
# =====================================================

def train_models(
    X_train,
    y_train,
    X_validation,
    y_validation
):

    candidates = {

        "Logistic Regression":
            LogisticRegression(
                max_iter=1000,
                random_state=RANDOM_STATE
            ),

        "Random Forest":
            RandomForestClassifier(
                n_estimators=150,
                max_depth=12,
                min_samples_leaf=10,
                random_state=RANDOM_STATE,
                n_jobs=-1
            )
    }

    trained_models = {}
    results = []

    for name, estimator in candidates.items():

        print("\n" + "=" * 60)
        print(f"Training: {name}")
        print("=" * 60)

        started = time.perf_counter()

        model = Pipeline([
            (
                "preprocessor",
                build_preprocessor()
            ),
            (
                "classifier",
                estimator
            )
        ])

        model.fit(
            X_train,
            y_train
        )

        metrics = evaluate_model(
            name,
            model,
            X_validation,
            y_validation
        )

        metrics["training_seconds"] = round(
            time.perf_counter() - started,
            2
        )

        trained_models[name] = model
        results.append(metrics)

        for metric, value in metrics.items():

            if isinstance(value, float):

                print(
                    f"{metric}: {value:.4f}"
                )

    comparison = pd.DataFrame(results)

    comparison = comparison.sort_values(
        ["roc_auc", "f1_score"],
        ascending=False
    )

    return trained_models, comparison


# =====================================================
# MODEL COMPARISON VISUALIZATION
# =====================================================

def save_comparison_chart(comparison):

    metrics = [
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "roc_auc"
    ]

    ax = comparison.set_index(
        "model"
    )[metrics].T.plot(
        kind="bar",
        figsize=(12, 6),
        color=["#2563EB", "#10B981"]
    )

    ax.set_title(
        "Delivery Risk Model Comparison - Validation"
    )

    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.05)

    plt.xticks(rotation=0)
    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "model_comparison.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


# =====================================================
# CONFUSION MATRIX
# =====================================================

def save_confusion_matrix(model, X_test, y_test):

    predictions = model.predict(X_test)

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    plt.figure(figsize=(7, 6))

    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=[
            "Not Late",
            "Late"
        ],
        yticklabels=[
            "Not Late",
            "Late"
        ]
    )

    plt.title(
        "Delivery Risk - Test Confusion Matrix"
    )

    plt.xlabel("Predicted Outcome")
    plt.ylabel("Actual Outcome")

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "confusion_matrix.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


# =====================================================
# ROC CURVE
# =====================================================

def save_roc_curve(model, X_test, y_test):

    probabilities = model.predict_proba(
        X_test
    )[:, 1]

    fpr, tpr, _ = roc_curve(
        y_test,
        probabilities
    )

    auc = roc_auc_score(
        y_test,
        probabilities
    )

    plt.figure(figsize=(8, 6))

    plt.plot(
        fpr,
        tpr,
        color="#2563EB",
        linewidth=2,
        label=f"ROC-AUC = {auc:.4f}"
    )

    plt.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        color="gray"
    )

    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("Delivery Risk - Test ROC Curve")

    plt.legend(loc="lower right")
    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "roc_curve.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


# =====================================================
# FEATURE IMPORTANCE
# =====================================================

def save_feature_importance(model):

    feature_names = (
        model.named_steps["preprocessor"]
        .get_feature_names_out()
    )

    classifier = model.named_steps[
        "classifier"
    ]

    if hasattr(
        classifier,
        "feature_importances_"
    ):

        importance = (
            classifier.feature_importances_
        )

    else:

        importance = np.abs(
            classifier.coef_[0]
        )

    importance_df = pd.DataFrame({
        "feature": feature_names,
        "importance": importance
    })

    importance_df = importance_df.sort_values(
        "importance",
        ascending=False
    )

    importance_df.to_csv(
        REPORT_DIR / "feature_importance.csv",
        index=False
    )

    top_features = (
        importance_df.head(15)
        .sort_values("importance")
    )

    plt.figure(figsize=(10, 7))

    plt.barh(
        top_features["feature"],
        top_features["importance"],
        color="#2563EB"
    )

    plt.title(
        "Top Model Feature Importance"
    )

    plt.xlabel("Model-Specific Importance")
    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "feature_importance.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()


# =====================================================
# MAIN TRAINING PIPELINE
# =====================================================

def main():

    print("=" * 70)
    print("SUPPLY CHAIN DELIVERY RISK PREDICTION")
    print("MACHINE LEARNING TRAINING PIPELINE")
    print("=" * 70)

    df = load_dataset()

    df = prepare_dataset(df)

    (
        X_train,
        y_train,
        X_validation,
        y_validation,
        X_test,
        y_test
    ) = split_dataset(df)

    models, comparison = train_models(
        X_train,
        y_train,
        X_validation,
        y_validation
    )

    best_name = comparison.iloc[0]["model"]

    best_model = models[best_name]

    # Refit selected model using training and
    # validation data before final testing.

    best_model.fit(
        pd.concat(
            [X_train, X_validation],
            ignore_index=True
        ),
        pd.concat(
            [y_train, y_validation],
            ignore_index=True
        )
    )

    test_metrics = evaluate_model(
        best_name,
        best_model,
        X_test,
        y_test
    )

    print("\n" + "=" * 70)
    print("FINAL MODEL EVALUATION")
    print("=" * 70)

    print(f"Selected model: {best_name}")

    for key, value in test_metrics.items():

        if isinstance(value, float):

            print(f"{key}: {value:.4f}")

    print(
        "\nMajority-class baseline accuracy:",
        round(
            y_test.value_counts(
                normalize=True
            ).max(),
            4
        )
    )

    predictions = best_model.predict(X_test)

    report = classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=[
            "Not Late",
            "Late Delivery"
        ],
        zero_division=0
    )

    print("\nClassification Report:")
    print(report)

    # SAVE TRAINED MODEL

    model_path = (
        MODEL_DIR / "delivery_risk_model.joblib"
    )

    joblib.dump(
        best_model,
        model_path
    )

    # SAVE VALIDATION RESULTS

    comparison.to_csv(
        REPORT_DIR / "model_comparison.csv",
        index=False
    )

    # SAVE FINAL TEST METRICS

    with open(
        REPORT_DIR / "test_metrics.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            test_metrics,
            file,
            indent=4
        )

    # SAVE MODEL METADATA

    metadata = {
        "model_name": best_name,
        "model_version": "1.0.0",
        "target": TARGET,
        "features": FEATURES,
        "categorical_features":
            CATEGORICAL_FEATURES,
        "numerical_features":
            NUMERICAL_FEATURES,
        "training_rows": len(X_train),
        "validation_rows": len(X_validation),
        "test_rows": len(X_test),
        "evaluation_method":
            "Chronological order-grouped split",
        "prediction_unit": "Order item",
        "test_metrics": test_metrics
    }

    with open(
        MODEL_DIR / "model_metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4
        )

    with open(
        REPORT_DIR / "classification_report.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(report)

    # GENERATE VISUAL REPORTS

    save_comparison_chart(comparison)

    save_confusion_matrix(
        best_model,
        X_test,
        y_test
    )

    save_roc_curve(
        best_model,
        X_test,
        y_test
    )

    save_feature_importance(best_model)

    print("\n" + "=" * 70)
    print("MODEL TRAINING COMPLETED")
    print("=" * 70)

    print(f"Saved model: {model_path}")
    print(f"Reports directory: {REPORT_DIR}")


if __name__ == "__main__":

    main()
