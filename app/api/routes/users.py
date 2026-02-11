from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, get_current_user, get_user_service, require_roles
from app.models.user import RoleEnum
from app.schemas.user import UserCreate, UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "",
    response_model=UserRead,
    status_code=201,
    dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
)
async def create_user(
    payload: UserCreate,
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> UserRead:
    return await user_service.create_user(payload)


@router.get(
    "",
    response_model=list[UserRead],
    dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
)
async def list_users(
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> list[UserRead]:
    return await user_service.list_users()


@router.get("/me", response_model=UserRead)
async def get_me(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> UserRead:
    from app.repositories.user_repository import UserRepository
    # Re-fetch full user from DB
    user = await user_service.user_repo.get_by_id(current_user.id)
    return UserRead.model_validate(user)
