import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr

from app.models.user import RoleEnum


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: RoleEnum = RoleEnum.INTERNAL
    supplier_id: uuid.UUID | None = None


class UserRead(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role: RoleEnum
    supplier_id: uuid.UUID | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
