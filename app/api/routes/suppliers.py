import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_supplier_service, require_roles
from app.models.user import RoleEnum
from app.schemas.supplier import SupplierCreate, SupplierRead
from app.services.supplier_service import SupplierService

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


@router.post(
    "",
    response_model=SupplierRead,
    status_code=201,
    dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
)
async def create_supplier(
    payload: SupplierCreate,
    supplier_service: Annotated[SupplierService, Depends(get_supplier_service)],
) -> SupplierRead:
    return await supplier_service.create_supplier(payload)


@router.get(
    "",
    response_model=list[SupplierRead],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.INTERNAL))],
)
async def list_suppliers(
    supplier_service: Annotated[SupplierService, Depends(get_supplier_service)],
) -> list[SupplierRead]:
    return await supplier_service.list_suppliers()


@router.get(
    "/{supplier_id}",
    response_model=SupplierRead,
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.INTERNAL))],
)
async def get_supplier(
    supplier_id: uuid.UUID,
    supplier_service: Annotated[SupplierService, Depends(get_supplier_service)],
) -> SupplierRead:
    return await supplier_service.get_supplier(supplier_id)
