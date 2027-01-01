
"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
Machine Learning Prediction Engine
Version 2.0
"""

import json
from pathlib import Path
from functools import lru_cache
from datetime import datetime, timezone

import joblib
import pandas as pd


# =====================================================
# MODEL CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR / "models" / "delivery_risk_model.joblib"
)

METADATA_PATH = (
    BASE_DIR / "models" / "model_metadata.json"
)

FEATURES = [
    "shipping_mode",
    "category_name",
    "order_item_quantity"
]

VALID_SHIPPING_MODES = {
    "Standard Class",
    "Second Class",
    "First Class",
    "Same Day"
}


# =====================================================
# LOAD TRAINED MODEL
# =====================================================

@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            "Trained delivery risk model not found. "
            "Run ml.train_delivery_model first."
        )

    if not METADATA_PATH.exists():

        raise FileNotFoundError(
            "Model metadata file not found."
        )

    # Load only the model trained locally
    # by our own training pipeline.

    model = joblib.load(MODEL_PATH)

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    if metadata.get("features") != FEATURES:

        raise ValueError(
            "Model feature configuration mismatch."
        )

    return model, metadata


# =====================================================
# RISK CLASSIFICATION
# =====================================================

def classify_risk(probability):

    if probability >= 0.70:

        return "High"

    elif probability >= 0.40:

        return "Medium"

    return "Low"


# =====================================================
# BUSINESS RECOMMENDATIONS
# =====================================================

def generate_recommendation(risk_level):

    recommendations = {

        "High": (
            "Prioritize shipment review, verify "
            "carrier capacity and evaluate "
            "expedited shipping options."
        ),

        "Medium": (
            "Monitor shipment progress and "
            "confirm scheduled dispatch."
        ),

        "Low": (
            "Continue standard fulfillment "
            "and routine shipment monitoring."
        )
    }

    return recommendations[risk_level]


# =====================================================
# DELIVERY RISK PREDICTION
# =====================================================

def predict_delivery_risk(
    shipping_mode,
    category_name,
    order_item_quantity
):

    shipping_mode = shipping_mode.strip()
    category_name = category_name.strip()

    if shipping_mode not in VALID_SHIPPING_MODES:

        raise ValueError(
            "Unsupported shipping mode."
        )

    if not category_name:

        raise ValueError(
            "Product category cannot be empty."
        )

    if (
        not isinstance(order_item_quantity, int)
        or isinstance(order_item_quantity, bool)
        or order_item_quantity <= 0
    ):

        raise ValueError(
            "Order quantity must be a positive integer."
        )

    model, metadata = load_model()

    # Validate categorical inputs against
    # categories observed during training.

    encoder = (
        model.named_steps["preprocessor"]
        .named_transformers_["categorical"]
        .named_steps["encoder"]
    )

    known_shipping_modes = set(
        encoder.categories_[0]
    )

    known_categories = set(
        encoder.categories_[1]
    )

    warnings = []

    if shipping_mode not in known_shipping_modes:

        warnings.append(
            "Shipping mode was not observed "
            "during historical training."
        )

    if category_name not in known_categories:

        warnings.append(
            "Product category was not observed "
            "during historical training."
        )

    # Prepare input using the same feature
    # names and order as the training pipeline.

    input_data = pd.DataFrame(
        [{
            "shipping_mode": shipping_mode,
            "category_name": category_name,
            "order_item_quantity": order_item_quantity
        }],
        columns=FEATURES
    )

    # Predict the probability of class 1:
    # Late Delivery.

    classes = list(model.classes_)

    late_class_index = classes.index(1)

    probability = float(
        model.predict_proba(input_data)
        [0][late_class_index]
    )

    risk_level = classify_risk(probability)

    return {

        "prediction": (
            "Late Delivery"
            if probability >= 0.50
            else "Not Late"
        ),

        "late_delivery_probability":
            round(probability, 6),

        "risk_percentage":
            round(probability * 100, 2),

        "risk_level": risk_level,

        "recommendation":
            generate_recommendation(risk_level),

        "model_name":
            metadata["model_name"],

        "model_version":
            metadata["model_version"],

        "input_features": {
            "shipping_mode": shipping_mode,
            "category_name": category_name,
            "order_item_quantity":
                order_item_quantity
        },

        "input_warnings": warnings,

        "prediction_scope": (
            "Historical order-item model; "
            "live performance not validated."
        ),

        "predicted_at": datetime.now(
            timezone.utc
        ).isoformat()
    }


# =====================================================
# LOCAL PREDICTION TEST
# =====================================================

if __name__ == "__main__":

    print("=" * 65)
    print("DELIVERY RISK PREDICTION ENGINE")
    print("=" * 65)

    model, metadata = load_model()

    encoder = (
        model.named_steps["preprocessor"]
        .named_transformers_["categorical"]
        .named_steps["encoder"]
    )

    # Select a category observed during training.

    category = str(
        encoder.categories_[1][0]
    )

    print("\nAvailable training categories:")

    print(
        encoder.categories_[1].tolist()
    )

    for shipping_mode in [
        "Standard Class",
        "Second Class",
        "First Class",
        "Same Day"
    ]:

        result = predict_delivery_risk(
            shipping_mode=shipping_mode,
            category_name=category,
            order_item_quantity=3
        )

        print("\n" + "-" * 65)

        print(
            json.dumps(
                result,
                indent=4
            )
        )

    print("\n" + "=" * 65)
    print("PREDICTION ENGINE TEST COMPLETED")
    print("=" * 65)
