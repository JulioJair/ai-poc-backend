import uuid
from datetime import date, datetime

from pydantic import BaseModel

from app.models.delivery_plan import DeliveryPlanStatusEnum


class DeliveryPlanItemCreate(BaseModel):
    po_item_id: uuid.UUID
    quantity: int
    planned_date: date


class DeliveryPlanCreate(BaseModel):
    purchase_order_id: uuid.UUID
    notes: str | None = None
    items: list[DeliveryPlanItemCreate]


class DeliveryPlanItemRead(BaseModel):
    id: uuid.UUID
    po_item_id: uuid.UUID
    quantity: int
    planned_date: date
    created_at: datetime

    model_config = {"from_attributes": True}


class DeliveryPlanRead(BaseModel):
    id: uuid.UUID
    purchase_order_id: uuid.UUID
    status: DeliveryPlanStatusEnum
    submitted_by: uuid.UUID | None
    notes: str | None
    created_at: datetime
    updated_at: datetime
    items: list[DeliveryPlanItemRead] = []

    model_config = {"from_attributes": True}


class DeliveryPlanSubmit(BaseModel):
    """Transition a DRAFT plan to SUBMITTED."""
    pass


class DeliveryPlanReview(BaseModel):
    """ADMIN/INTERNAL approve or reject a submitted plan."""
    status: DeliveryPlanStatusEnum
    notes: str | None = None
