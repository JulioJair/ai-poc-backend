"""
Placeholder integration for syncing suppliers and purchase orders from ZeCore.

In production this would call the ZeCore REST API. For the MVP, it provides
the scaffolding so that a background job can invoke `sync_suppliers` and
`sync_purchase_orders` without any real external connection.
"""

import logging
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.purchase_order import POStatusEnum, PurchaseOrder
from app.models.purchase_order_item import PurchaseOrderItem
from app.models.supplier import Supplier
from app.repositories.purchase_order_repository import PurchaseOrderRepository
from app.repositories.supplier_repository import SupplierRepository

logger = logging.getLogger(__name__)


async def _fetch_suppliers_from_zecore() -> list[dict]:
    """Placeholder — would call GET {ZECORE_API_BASE_URL}/suppliers."""
    logger.info("ZeCore sync: fetching suppliers (placeholder, returning empty list)")
    # Example shape:
    # [{"code": "SUP-001", "name": "Acme Corp", "contact_email": "acme@example.com"}]
    return []


async def _fetch_purchase_orders_from_zecore() -> list[dict]:
    """Placeholder — would call GET {ZECORE_API_BASE_URL}/purchase-orders."""
    logger.info("ZeCore sync: fetching purchase orders (placeholder, returning empty list)")
    return []


async def sync_suppliers(db: AsyncSession) -> int:
    """Pull suppliers from ZeCore and upsert them locally. Returns count synced."""
    repo = SupplierRepository(db)
    raw_suppliers = await _fetch_suppliers_from_zecore()
    count = 0
    for data in raw_suppliers:
        supplier = Supplier(
            name=data["name"],
            code=data["code"],
            contact_email=data.get("contact_email"),
        )
        await repo.upsert(supplier)
        count += 1
    return count


async def sync_purchase_orders(db: AsyncSession) -> int:
    """Pull POs from ZeCore and create any that don't exist locally. Returns count created."""
    po_repo = PurchaseOrderRepository(db)
    supplier_repo = SupplierRepository(db)
    raw_pos = await _fetch_purchase_orders_from_zecore()
    count = 0
    for data in raw_pos:
        existing = await po_repo.get_by_po_number(data["po_number"])
        if existing:
            continue
        supplier = await supplier_repo.get_by_code(data["supplier_code"])
        if not supplier:
            logger.warning("ZeCore sync: supplier %s not found, skipping PO %s", data["supplier_code"], data["po_number"])
            continue
        po = PurchaseOrder(
            po_number=data["po_number"],
            supplier_id=supplier.id,
            status=POStatusEnum(data.get("status", "OPEN")),
            committed_date=date.fromisoformat(data["committed_date"]) if data.get("committed_date") else None,
            items=[
                PurchaseOrderItem(
                    product_name=item["product_name"],
                    quantity=item["quantity"],
                    committed_date=date.fromisoformat(item["committed_date"]) if item.get("committed_date") else None,
                )
                for item in data.get("items", [])
            ],
        )
        await po_repo.create(po)
        count += 1
    return count
