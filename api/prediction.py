
"""
REAL-TIME SUPPLY CHAIN INTELLIGENCE SYSTEM
Delivery Risk Prediction API
Version 2.0
"""

import logging
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ml.predict_delivery import (
    predict_delivery_risk,
    load_model
)


logger = logging.getLogger(__name__)


# =====================================================
# API ROUTER
# =====================================================

router = APIRouter(
    prefix="/api/v1/ml",
    tags=["Machine Learning"]
)


# =====================================================
# REQUEST VALIDATION
# =====================================================

class DeliveryPredictionRequest(BaseModel):

    shipping_mode: Literal[
        "Standard Class",
        "Second Class",
        "First Class",
        "Same Day"
    ]

    category_name: str = Field(
        min_length=1,
        max_length=150
    )

    order_item_quantity: int = Field(
        gt=0,
        le=10000,
        strict=True
    )


# =====================================================
# MODEL INFORMATION ENDPOINT
# =====================================================

@router.get("/model-info")
def get_model_information():

    try:

        model, metadata = load_model()

        encoder = (
            model.named_steps["preprocessor"]
            .named_transformers_["categorical"]
            .named_steps["encoder"]
        )

        return {

            "status": "available",

            "model_name":
                metadata["model_name"],

            "model_version":
                metadata["model_version"],

            "features":
                metadata["features"],

            "evaluation_method":
                metadata["evaluation_method"],

            "prediction_unit":
                metadata["prediction_unit"],

            "test_metrics":
                metadata["test_metrics"],

            "supported_categories":
                encoder.categories_[1].tolist(),

            "training_shipping_modes":
                encoder.categories_[0].tolist(),

            "risk_thresholds": {
                "low_below": 0.40,
                "high_at_or_above": 0.70
            },

            "live_validation":
                "Not yet established"
        }

    except FileNotFoundError:

        raise HTTPException(
            status_code=503,
            detail="Trained model is unavailable."
        )

    except Exception as error:

        logger.error(
            "Model loading failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to load model information."
        )


# =====================================================
# DELIVERY RISK PREDICTION ENDPOINT
# =====================================================

@router.post("/predict-delivery")
def predict_delivery(
    request: DeliveryPredictionRequest
):

    try:

        result = predict_delivery_risk(
            shipping_mode=request.shipping_mode,
            category_name=request.category_name,
            order_item_quantity=(
                request.order_item_quantity
            )
        )

        return {
            "status": "success",
            **result
        }

    except FileNotFoundError:

        raise HTTPException(
            status_code=503,
            detail="Prediction model is unavailable."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:

        logger.error(
            "Prediction failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=500,
            detail="Delivery risk prediction failed."
        )
