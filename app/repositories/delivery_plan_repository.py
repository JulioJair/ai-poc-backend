import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.delivery_plan import DeliveryPlan, DeliveryPlanItem


class DeliveryPlanRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, plan_id: uuid.UUID) -> DeliveryPlan | None:
        result = await self.db.execute(
            select(DeliveryPlan)
            .options(selectinload(DeliveryPlan.items).selectinload(DeliveryPlanItem.po_item))
            .where(DeliveryPlan.id == plan_id)
        )
        return result.scalar_one_or_none()

    async def list_by_po(self, po_id: uuid.UUID) -> list[DeliveryPlan]:
        result = await self.db.execute(
            select(DeliveryPlan)
            .options(selectinload(DeliveryPlan.items))
            .where(DeliveryPlan.purchase_order_id == po_id)
            .order_by(DeliveryPlan.created_at.desc())
        )
        return list(result.scalars().all())

    async def list_by_supplier(self, supplier_id: uuid.UUID) -> list[DeliveryPlan]:
        from app.models.purchase_order import PurchaseOrder

        result = await self.db.execute(
            select(DeliveryPlan)
            .join(PurchaseOrder, DeliveryPlan.purchase_order_id == PurchaseOrder.id)
            .options(selectinload(DeliveryPlan.items))
            .where(PurchaseOrder.supplier_id == supplier_id)
            .order_by(DeliveryPlan.created_at.desc())
        )
        return list(result.scalars().all())

    async def list_all(self) -> list[DeliveryPlan]:
        result = await self.db.execute(
            select(DeliveryPlan)
            .options(selectinload(DeliveryPlan.items))
            .order_by(DeliveryPlan.created_at.desc())
        )
        return list(result.scalars().all())

    async def create(self, plan: DeliveryPlan) -> DeliveryPlan:
        self.db.add(plan)
        await self.db.commit()
        await self.db.refresh(plan)
        return plan

    async def update(self, plan: DeliveryPlan) -> DeliveryPlan:
        await self.db.commit()
        await self.db.refresh(plan)
        return plan
