from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, get_current_user, get_dashboard_service
from app.models.user import RoleEnum
from app.schemas.dashboard import DashboardSummary
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardSummary)
async def get_dashboard(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    dashboard_service: Annotated[DashboardService, Depends(get_dashboard_service)],
) -> DashboardSummary:
    supplier_id = current_user.supplier_id if current_user.role == RoleEnum.SUPPLIER else None
    return await dashboard_service.get_summary(supplier_id=supplier_id)
