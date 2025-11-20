from typing import Optional

from fastapi import HTTPException, status

from src.auth.security import create_access_token, create_refresh_token, verify_password
from src.repositories.user import UserRepository
from src.schemas.auth import Token, UserLogin


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def authenticate_user(self, login_data: UserLogin) -> Optional[Token]:
        user = await self.user_repo.get_by_email(login_data.email)
        if not user or not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Для упрощения возвращаем только первую организацию пользователя
        org_member = user.organizations[0] if user.organizations else None
        organization_id = org_member.organization_id if org_member else None

        access_token = create_access_token(
            data={"sub": str(user.id), "org_id": organization_id}
        )
        refresh_token = create_refresh_token(
            data={"sub": str(user.id), "org_id": organization_id}
        )

        return Token(
            access_token=access_token,
            token_type="bearer",
            refresh_token=refresh_token
        )

    async def register_user(self, email: str, password: str, name: str, organization_name: str) -> Token:
        # Проверяем, существует ли пользователь
        existing_user = await self.user_repo.get_by_email(email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        user = await self.user_repo.create_user_with_organization(
            email=email, password=password, name=name, organization_name=organization_name
        )

        access_token = create_access_token(
            data={"sub": str(user.id), "org_id": user.organizations[0].organization_id}
        )
        refresh_token = create_refresh_token(
            data={"sub": str(user.id), "org_id": user.organizations[0].organization_id}
        )

        return Token(
            access_token=access_token,
            token_type="bearer",
            refresh_token=refresh_token
        )
