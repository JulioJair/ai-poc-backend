import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.purchase_order import PurchaseOrder
from app.models.purchase_order_item import PurchaseOrderItem


class PurchaseOrderRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, po_id: uuid.UUID) -> PurchaseOrder | None:
        result = await self.db.execute(
            select(PurchaseOrder)
            .options(selectinload(PurchaseOrder.items))
            .where(PurchaseOrder.id == po_id)
        )
        return result.scalar_one_or_none()

    async def get_by_po_number(self, po_number: str) -> PurchaseOrder | None:
        result = await self.db.execute(
            select(PurchaseOrder).where(PurchaseOrder.po_number == po_number)
        )
        return result.scalar_one_or_none()

    async def list_by_supplier(self, supplier_id: uuid.UUID) -> list[PurchaseOrder]:
        result = await self.db.execute(
            select(PurchaseOrder)
            .options(selectinload(PurchaseOrder.items))
            .where(PurchaseOrder.supplier_id == supplier_id)
            .order_by(PurchaseOrder.created_at.desc())
        )
        return list(result.scalars().all())

    async def list_all(self) -> list[PurchaseOrder]:
        result = await self.db.execute(
            select(PurchaseOrder)
            .options(selectinload(PurchaseOrder.items))
            .order_by(PurchaseOrder.created_at.desc())
        )
        return list(result.scalars().all())

    async def create(self, po: PurchaseOrder) -> PurchaseOrder:
        self.db.add(po)
        await self.db.commit()
        await self.db.refresh(po)
        return po

    async def get_item_by_id(self, item_id: uuid.UUID) -> PurchaseOrderItem | None:
        return await self.db.get(PurchaseOrderItem, item_id)
