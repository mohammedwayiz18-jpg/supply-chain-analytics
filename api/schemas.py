
"""
Pydantic validation schemas for the
Real-Time Supply Chain Intelligence System.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AwareDatetime,
    model_validator
)


class OrderData(BaseModel):

    model_config = ConfigDict(extra="forbid")

    order_id: UUID

    customer_id: str = Field(
        min_length=1, max_length=50
    )

    product_id: str = Field(
        min_length=1, max_length=50
    )

    product_name: str = Field(
        min_length=1, max_length=150
    )

    category: str = Field(
        min_length=1, max_length=100
    )

    quantity: int = Field(
        gt=0, le=10000
    )

    unit_price: Decimal = Field(
        ge=0, max_digits=12, decimal_places=2
    )

    unit_cost: Decimal = Field(
        ge=0, max_digits=12, decimal_places=2
    )

    country: str = Field(
        min_length=1, max_length=100
    )

    region: str = Field(
        min_length=1, max_length=100
    )

    shipping_mode: Literal[
        "Standard Class",
        "Second Class",
        "First Class",
        "Same Day"
    ]

    order_status: Literal["Pending"] = "Pending"

    order_timestamp: AwareDatetime


class OrderEvent(BaseModel):

    model_config = ConfigDict(extra="forbid")

    event_id: UUID

    event_type: Literal["ORDER_CREATED"]

    entity_id: UUID

    event_timestamp: AwareDatetime

    event_data: OrderData

    @model_validator(mode="after")
    def validate_entity_id(self):

        if self.entity_id != self.event_data.order_id:
            raise ValueError(
                "Entity ID must match the order ID."
            )

        return self


class EventResponse(BaseModel):

    status: str

    message: str

    event_id: UUID

    order_id: UUID


class HealthResponse(BaseModel):

    status: str

    application: str

    version: str

    database: str

    timestamp: datetime
