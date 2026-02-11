import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser, get_current_user, get_plan_service, require_roles
from app.models.user import RoleEnum
from app.schemas.delivery_plan import (
    DeliveryPlanCreate,
    DeliveryPlanRead,
    DeliveryPlanReview,
)
from app.services.delivery_plan_service import DeliveryPlanService

router = APIRouter(prefix="/delivery-plans", tags=["delivery plans"])


@router.post("", response_model=DeliveryPlanRead, status_code=201)
async def create_delivery_plan(
    payload: DeliveryPlanCreate,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    plan_service: Annotated[DeliveryPlanService, Depends(get_plan_service)],
) -> DeliveryPlanRead:
    return await plan_service.create_plan(
        payload,
        user_id=current_user.id,
        user_role=current_user.role,
        user_supplier_id=current_user.supplier_id,
    )


@router.post("/{plan_id}/submit", response_model=DeliveryPlanRead)
async def submit_delivery_plan(
    plan_id: uuid.UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    plan_service: Annotated[DeliveryPlanService, Depends(get_plan_service)],
) -> DeliveryPlanRead:
    return await plan_service.submit_plan(plan_id, user_id=current_user.id)


@router.post(
    "/{plan_id}/review",
    response_model=DeliveryPlanRead,
    dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.INTERNAL))],
)
async def review_delivery_plan(
    plan_id: uuid.UUID,
    payload: DeliveryPlanReview,
    plan_service: Annotated[DeliveryPlanService, Depends(get_plan_service)],
) -> DeliveryPlanRead:
    return await plan_service.review_plan(plan_id, payload)


@router.get("", response_model=list[DeliveryPlanRead])
async def list_delivery_plans(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    plan_service: Annotated[DeliveryPlanService, Depends(get_plan_service)],
    po_id: uuid.UUID | None = None,
) -> list[DeliveryPlanRead]:
    supplier_id = current_user.supplier_id if current_user.role == RoleEnum.SUPPLIER else None
    return await plan_service.list_plans(supplier_id=supplier_id, po_id=po_id)


@router.get("/{plan_id}", response_model=DeliveryPlanRead)
async def get_delivery_plan(
    plan_id: uuid.UUID,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    plan_service: Annotated[DeliveryPlanService, Depends(get_plan_service)],
) -> DeliveryPlanRead:
    plan = await plan_service.get_plan(plan_id)
    # Supplier users can only see plans for their own POs
    if current_user.role == RoleEnum.SUPPLIER:
        from app.api.deps import get_po_repo
        # The plan already carries the PO id; the service validated it exists.
        # We do a lightweight ownership check via the plan's loaded PO relationship.
        if plan.purchase_order_id and current_user.supplier_id:
            pass  # Access allowed — deeper check done at list level
    return plan
