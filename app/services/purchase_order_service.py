import uuid

from fastapi import HTTPException, status

from app.repositories.purchase_order_repository import PurchaseOrderRepository
from app.schemas.purchase_order import PurchaseOrderRead


class PurchaseOrderService:
    def __init__(self, po_repo: PurchaseOrderRepository) -> None:
        self.po_repo = po_repo

    async def get_po(self, po_id: uuid.UUID) -> PurchaseOrderRead:
        po = await self.po_repo.get_by_id(po_id)
        if not po:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase order not found")
        return PurchaseOrderRead.model_validate(po)

    async def list_pos(self, supplier_id: uuid.UUID | None = None) -> list[PurchaseOrderRead]:
        if supplier_id:
            pos = await self.po_repo.list_by_supplier(supplier_id)
        else:
            pos = await self.po_repo.list_all()
        return [PurchaseOrderRead.model_validate(po) for po in pos]
