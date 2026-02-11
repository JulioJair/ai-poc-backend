import uuid

from fastapi import HTTPException, status

from app.models.supplier import Supplier
from app.repositories.supplier_repository import SupplierRepository
from app.schemas.supplier import SupplierCreate, SupplierRead


class SupplierService:
    def __init__(self, supplier_repo: SupplierRepository) -> None:
        self.supplier_repo = supplier_repo

    async def create_supplier(self, payload: SupplierCreate) -> SupplierRead:
        existing = await self.supplier_repo.get_by_code(payload.code)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Supplier code '{payload.code}' already exists",
            )
        supplier = Supplier(
            name=payload.name,
            code=payload.code,
            contact_email=payload.contact_email,
        )
        supplier = await self.supplier_repo.create(supplier)
        return SupplierRead.model_validate(supplier)

    async def get_supplier(self, supplier_id: uuid.UUID) -> SupplierRead:
        supplier = await self.supplier_repo.get_by_id(supplier_id)
        if not supplier:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
        return SupplierRead.model_validate(supplier)

    async def list_suppliers(self) -> list[SupplierRead]:
        suppliers = await self.supplier_repo.list_all()
        return [SupplierRead.model_validate(s) for s in suppliers]
