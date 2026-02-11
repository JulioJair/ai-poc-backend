"""
Seed script — creates an initial ADMIN user and a sample supplier with PO data.

Run with:
    python -m app.utils.seed
"""

import asyncio
import uuid
from datetime import date, datetime, timezone

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import async_session_factory, engine
from app.models.delivery_plan import DeliveryPlan, DeliveryPlanItem
from app.models.purchase_order import POStatusEnum, PurchaseOrder
from app.models.purchase_order_item import PurchaseOrderItem
from app.models.supplier import Supplier
from app.models.user import RoleEnum, User


async def seed() -> None:
    # Create tables if they don't exist (useful for quick dev; migrations are preferred)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as db:
        # --- Supplier ---
        supplier = Supplier(
            id=uuid.uuid4(),
            name="Acme Corp",
            code="ACME-001",
            contact_email="acme@example.com",
        )
        db.add(supplier)
        await db.flush()

        # --- Admin user ---
        admin = User(
            email="admin@zecore.com",
            hashed_password=hash_password("admin"),
            full_name="System Admin",
            role=RoleEnum.ADMIN,
        )
        db.add(admin)

        # --- Supplier user ---
        supplier_user = User(
            email="supplier@acme.com",
            hashed_password=hash_password("supplier"),
            full_name="Acme Supplier User",
            role=RoleEnum.SUPPLIER,
            supplier_id=supplier.id,
        )
        db.add(supplier_user)

        # --- Purchase order with items ---
        po = PurchaseOrder(
            id=uuid.uuid4(),
            po_number="PO-2025-0001",
            supplier_id=supplier.id,
            status=POStatusEnum.OPEN,
            committed_date=date(2025, 3, 15),
        )
        db.add(po)
        await db.flush()

        items = [
            PurchaseOrderItem(
                purchase_order_id=po.id,
                product_name="Widget A",
                quantity=100,
                committed_date=date(2025, 3, 10),
            ),
            PurchaseOrderItem(
                purchase_order_id=po.id,
                product_name="Widget B",
                quantity=250,
                committed_date=date(2025, 3, 12),
            ),
        ]
        db.add_all(items)
        await db.commit()

        print("Seed complete.")
        print(f"  Admin: admin@zecore.com / admin")
        print(f"  Supplier user: supplier@acme.com / supplier")
        print(f"  Supplier: {supplier.name} ({supplier.code})")
        print(f"  PO: {po.po_number} with {len(items)} items")


if __name__ == "__main__":
    asyncio.run(seed())
