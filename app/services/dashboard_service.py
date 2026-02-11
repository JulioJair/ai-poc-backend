import uuid
from datetime import date

from app.models.delivery_plan import DeliveryPlanStatusEnum
from app.repositories.delivery_plan_repository import DeliveryPlanRepository
from app.repositories.purchase_order_repository import PurchaseOrderRepository
from app.schemas.dashboard import DashboardSummary


class DashboardService:
    def __init__(
        self,
        po_repo: PurchaseOrderRepository,
        plan_repo: DeliveryPlanRepository,
    ) -> None:
        self.po_repo = po_repo
        self.plan_repo = plan_repo

    async def get_summary(self, supplier_id: uuid.UUID | None = None) -> DashboardSummary:
        if supplier_id:
            pos = await self.po_repo.list_by_supplier(supplier_id)
            plans = await self.plan_repo.list_by_supplier(supplier_id)
        else:
            pos = await self.po_repo.list_all()
            plans = await self.plan_repo.list_all()

        po_ids_with_plan = {p.purchase_order_id for p in plans}
        total = len(pos)
        with_plan = sum(1 for po in pos if po.id in po_ids_with_plan)
        without_plan = total - with_plan

        today = date.today()
        delayed = 0
        for plan in plans:
            if plan.status in (DeliveryPlanStatusEnum.DRAFT, DeliveryPlanStatusEnum.SUBMITTED):
                for item in plan.items:
                    if item.planned_date < today:
                        delayed += 1
                        break

        # Placeholder metric: ratio of approved plans to total plans
        approved = sum(1 for p in plans if p.status == DeliveryPlanStatusEnum.APPROVED)
        performance = (approved / len(plans) * 100) if plans else 0.0

        return DashboardSummary(
            total_pos=total,
            pos_with_plan=with_plan,
            pos_without_plan=without_plan,
            delayed_plans=delayed,
            supplier_performance_placeholder=round(performance, 2),
        )
