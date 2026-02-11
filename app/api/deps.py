import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import RoleEnum
from app.repositories.delivery_plan_repository import DeliveryPlanRepository
from app.repositories.purchase_order_repository import PurchaseOrderRepository
from app.repositories.supplier_repository import SupplierRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.dashboard_service import DashboardService
from app.services.delivery_plan_service import DeliveryPlanService
from app.services.purchase_order_service import PurchaseOrderService
from app.services.supplier_service import SupplierService
from app.services.user_service import UserService

bearer_scheme = HTTPBearer()

DB = Annotated[AsyncSession, Depends(get_db)]


# --- Token / current user helpers ----------------------------------------

class CurrentUser:
    """Lightweight carrier parsed from the JWT — no DB hit."""

    def __init__(self, user_id: uuid.UUID, role: RoleEnum, supplier_id: uuid.UUID | None) -> None:
        self.id = user_id
        self.role = role
        self.supplier_id = supplier_id


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
) -> CurrentUser:
    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    try:
        user_id = uuid.UUID(payload["sub"])
        role = RoleEnum(payload["role"])
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Malformed token") from exc
    supplier_id = uuid.UUID(payload["supplier_id"]) if payload.get("supplier_id") else None
    return CurrentUser(user_id=user_id, role=role, supplier_id=supplier_id)


def require_roles(*roles: RoleEnum):
    """Return a dependency that rejects users outside the listed roles."""

    async def _check(user: Annotated[CurrentUser, Depends(get_current_user)]) -> CurrentUser:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return user

    return _check


# --- Repository factories ------------------------------------------------

def get_user_repo(db: DB) -> UserRepository:
    return UserRepository(db)


def get_supplier_repo(db: DB) -> SupplierRepository:
    return SupplierRepository(db)


def get_po_repo(db: DB) -> PurchaseOrderRepository:
    return PurchaseOrderRepository(db)


def get_plan_repo(db: DB) -> DeliveryPlanRepository:
    return DeliveryPlanRepository(db)


# --- Service factories ---------------------------------------------------

def get_auth_service(user_repo: Annotated[UserRepository, Depends(get_user_repo)]) -> AuthService:
    return AuthService(user_repo)


def get_user_service(user_repo: Annotated[UserRepository, Depends(get_user_repo)]) -> UserService:
    return UserService(user_repo)


def get_supplier_service(
    supplier_repo: Annotated[SupplierRepository, Depends(get_supplier_repo)],
) -> SupplierService:
    return SupplierService(supplier_repo)


def get_po_service(po_repo: Annotated[PurchaseOrderRepository, Depends(get_po_repo)]) -> PurchaseOrderService:
    return PurchaseOrderService(po_repo)


def get_plan_service(
    plan_repo: Annotated[DeliveryPlanRepository, Depends(get_plan_repo)],
    po_repo: Annotated[PurchaseOrderRepository, Depends(get_po_repo)],
) -> DeliveryPlanService:
    return DeliveryPlanService(plan_repo, po_repo)


def get_dashboard_service(
    po_repo: Annotated[PurchaseOrderRepository, Depends(get_po_repo)],
    plan_repo: Annotated[DeliveryPlanRepository, Depends(get_plan_repo)],
) -> DashboardService:
    return DashboardService(po_repo, plan_repo)
