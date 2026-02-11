import uuid
from datetime import date, datetime, timedelta, timezone

from fastapi import HTTPException, status

from app.core.config import settings
from app.models.delivery_plan import DeliveryPlan, DeliveryPlanItem, DeliveryPlanStatusEnum
from app.models.user import RoleEnum
from app.repositories.delivery_plan_repository import DeliveryPlanRepository
from app.repositories.purchase_order_repository import PurchaseOrderRepository
from app.schemas.delivery_plan import (
    DeliveryPlanCreate,
    DeliveryPlanRead,
    DeliveryPlanReview,
)


class DeliveryPlanService:
    def __init__(
        self,
        plan_repo: DeliveryPlanRepository,
        po_repo: PurchaseOrderRepository,
    ) -> None:
        self.plan_repo = plan_repo
        self.po_repo = po_repo

    # --- helpers ----------------------------------------------------------

    def _check_deadline(self, po_created_at: datetime) -> None:
        deadline = po_created_at + timedelta(hours=settings.DELIVERY_PLAN_DEADLINE_HOURS)
        if datetime.now(timezone.utc) > deadline:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"Delivery plan must be submitted within "
                    f"{settings.DELIVERY_PLAN_DEADLINE_HOURS} hours of PO creation"
                ),
            )

    def _validate_items(
        self,
        plan_items: list[dict],
        po_item_map: dict[uuid.UUID, int],
    ) -> None:
        today = date.today()
        tolerance = settings.DELIVERY_TOLERANCE_PERCENT

        for item in plan_items:
            po_item_id = item["po_item_id"]
            if po_item_id not in po_item_map:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"PO item {po_item_id} does not belong to this purchase order",
                )

            max_qty = po_item_map[po_item_id] * (1 + tolerance / 100)
            if item["quantity"] > max_qty:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=(
                        f"Quantity {item['quantity']} for PO item {po_item_id} "
                        f"exceeds allowed maximum of {max_qty:.0f}"
                    ),
                )
            if item["quantity"] <= 0:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Quantity must be greater than zero",
                )

            if item["planned_date"] < today:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Planned date {item['planned_date']} cannot be in the past",
                )

    # --- public -----------------------------------------------------------

    async def create_plan(
        self,
        payload: DeliveryPlanCreate,
        user_id: uuid.UUID,
        user_role: str,
        user_supplier_id: uuid.UUID | None,
    ) -> DeliveryPlanRead:
        po = await self.po_repo.get_by_id(payload.purchase_order_id)
        if not po:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase order not found")

        # Supplier users can only create plans for their own POs
        if user_role == RoleEnum.SUPPLIER and po.supplier_id != user_supplier_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your purchase order")

        self._check_deadline(po.created_at)

        po_item_map = {item.id: item.quantity for item in po.items}
        raw_items = [
            {"po_item_id": i.po_item_id, "quantity": i.quantity, "planned_date": i.planned_date}
            for i in payload.items
        ]
        self._validate_items(raw_items, po_item_map)

        plan = DeliveryPlan(
            purchase_order_id=po.id,
            submitted_by=user_id,
            notes=payload.notes,
            status=DeliveryPlanStatusEnum.DRAFT,
            items=[
                DeliveryPlanItem(
                    po_item_id=i.po_item_id,
                    quantity=i.quantity,
                    planned_date=i.planned_date,
                )
                for i in payload.items
            ],
        )
        plan = await self.plan_repo.create(plan)
        return DeliveryPlanRead.model_validate(plan)

    async def submit_plan(self, plan_id: uuid.UUID, user_id: uuid.UUID) -> DeliveryPlanRead:
        plan = await self.plan_repo.get_by_id(plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery plan not found")
        if plan.status != DeliveryPlanStatusEnum.DRAFT:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Cannot submit a plan with status {plan.status.value}",
            )
        plan.status = DeliveryPlanStatusEnum.SUBMITTED
        plan = await self.plan_repo.update(plan)
        return DeliveryPlanRead.model_validate(plan)

    async def review_plan(self, plan_id: uuid.UUID, payload: DeliveryPlanReview) -> DeliveryPlanRead:
        plan = await self.plan_repo.get_by_id(plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery plan not found")
        if plan.status != DeliveryPlanStatusEnum.SUBMITTED:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Only submitted plans can be reviewed",
            )
        if payload.status not in (DeliveryPlanStatusEnum.APPROVED, DeliveryPlanStatusEnum.REJECTED):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Review must set status to APPROVED or REJECTED",
            )
        plan.status = payload.status
        if payload.notes:
            plan.notes = payload.notes
        plan = await self.plan_repo.update(plan)
        return DeliveryPlanRead.model_validate(plan)

    async def get_plan(self, plan_id: uuid.UUID) -> DeliveryPlanRead:
        plan = await self.plan_repo.get_by_id(plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery plan not found")
        return DeliveryPlanRead.model_validate(plan)

    async def list_plans(
        self,
        supplier_id: uuid.UUID | None = None,
        po_id: uuid.UUID | None = None,
    ) -> list[DeliveryPlanRead]:
        if po_id:
            plans = await self.plan_repo.list_by_po(po_id)
        elif supplier_id:
            plans = await self.plan_repo.list_by_supplier(supplier_id)
        else:
            plans = await self.plan_repo.list_all()
        return [DeliveryPlanRead.model_validate(p) for p in plans]
