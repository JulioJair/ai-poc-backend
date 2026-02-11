import uuid
from datetime import date, datetime

from pydantic import BaseModel

from app.models.purchase_order import POStatusEnum


class PurchaseOrderItemRead(BaseModel):
    id: uuid.UUID
    product_name: str
    quantity: int
    committed_date: date | None
    created_at: datetime

    model_config = {"from_attributes": True}


class PurchaseOrderRead(BaseModel):
    id: uuid.UUID
    po_number: str
    supplier_id: uuid.UUID
    status: POStatusEnum
    committed_date: date | None
    created_at: datetime
    items: list[PurchaseOrderItemRead] = []

    model_config = {"from_attributes": True}
