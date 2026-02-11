import uuid
from datetime import datetime

from pydantic import BaseModel


class SupplierCreate(BaseModel):
    name: str
    code: str
    contact_email: str | None = None


class SupplierRead(BaseModel):
    id: uuid.UUID
    name: str
    code: str
    contact_email: str | None
    is_synced: bool
    created_at: datetime

    model_config = {"from_attributes": True}
