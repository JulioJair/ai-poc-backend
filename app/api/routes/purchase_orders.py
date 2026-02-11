import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, get_current_user, get_po_service
from app.models.user import RoleEnum
from app.schemas.purchase_order import PurchaseOrderRead
from app.services.purchase_order_service import PurchaseOrderService

router = APIRouter(prefix="/purchase-orders", tags=["purchase orders"])


@router.get("", response_model=list[PurchaseOrderRead])
async def list_purchase_orders(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    po_service: Annotated[PurchaseOrderService, Depends(get_po_service)],
) -> list[PurchaseOrderRead]:
    # Suppliers only see their own POs
    supplier_id = current_user.supplier_id if current_user.role == RoleEnum.SUPPLIER else None
    return await po_service.list_pos(supplier_id=supplier_id)


@router.get("/{po_id}", response_model=PurchaseOrderRead)
async def get_purchase_order(
    po_id: uuid.UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    po_service: Annotated[PurchaseOrderService, Depends(get_po_service)],
) -> PurchaseOrderRead:
    po = await po_service.get_po(po_id)
    if current_user.role == RoleEnum.SUPPLIER and po.supplier_id != current_user.supplier_id:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your purchase order")
    return po
