import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.supplier import Supplier


class SupplierRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, supplier_id: uuid.UUID) -> Supplier | None:
        return await self.db.get(Supplier, supplier_id)

    async def get_by_code(self, code: str) -> Supplier | None:
        result = await self.db.execute(select(Supplier).where(Supplier.code == code))
        return result.scalar_one_or_none()

    async def create(self, supplier: Supplier) -> Supplier:
        self.db.add(supplier)
        await self.db.commit()
        await self.db.refresh(supplier)
        return supplier

    async def upsert(self, supplier: Supplier) -> Supplier:
        """Used by ZeCore sync — insert or update by code."""
        existing = await self.get_by_code(supplier.code)
        if existing:
            existing.name = supplier.name
            existing.contact_email = supplier.contact_email
            existing.is_synced = True
            await self.db.commit()
            await self.db.refresh(existing)
            return existing
        supplier.is_synced = True
        return await self.create(supplier)

    async def list_all(self) -> list[Supplier]:
        result = await self.db.execute(select(Supplier).order_by(Supplier.name))
        return list(result.scalars().all())
