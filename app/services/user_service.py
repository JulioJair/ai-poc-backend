from fastapi import HTTPException, status

from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserRead


class UserService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def create_user(self, payload: UserCreate) -> UserRead:
        existing = await self.user_repo.get_by_email(payload.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )
        user = User(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
            role=payload.role,
            supplier_id=payload.supplier_id,
        )
        user = await self.user_repo.create(user)
        return UserRead.model_validate(user)

    async def list_users(self) -> list[UserRead]:
        users = await self.user_repo.list_all()
        return [UserRead.model_validate(u) for u in users]
