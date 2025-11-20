from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.security import create_access_token, create_refresh_token, verify_token
from src.core.database import get_db
from src.models.models import OrganizationMember, User
from src.repositories.user import UserRepository
from src.schemas.auth import Token, TokenRefresh, UserLogin, UserRegister
from src.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=Token)
async def register(
        user_data: UserRegister,
        db: AsyncSession = Depends(get_db)
):
    user_repo = UserRepository(db)
    auth_service = AuthService(user_repo)

    return await auth_service.register_user(
        email=user_data.email,
        password=user_data.password,
        name=user_data.name,
        organization_name=user_data.organization_name
    )


@router.post("/login", response_model=Token)
async def login(
        login_data: UserLogin,
        db: AsyncSession = Depends(get_db)
):
    user_repo = UserRepository(db)
    auth_service = AuthService(user_repo)

    return await auth_service.authenticate_user(login_data)


@router.post("/refresh", response_model=Token)
async def refresh_token(
    token_data: TokenRefresh,
    db: AsyncSession = Depends(get_db)
):
    """
    Обновление access_token с помощью refresh_token
    """
    token_data = verify_token(token_data.refresh_token)

    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_repo = UserRepository(db)
    user = await user_repo.get(User, token_data.user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    org_member_stmt = select(OrganizationMember).where(
        OrganizationMember.user_id == user.id
    ).limit(1)

    result = await user_repo._session.execute(org_member_stmt)
    org_member = result.scalar_one_or_none()

    organization_id = org_member.organization_id if org_member else None

    new_access_token = create_access_token(
        data={"sub": str(user.id), "org_id": organization_id}
    )

    refresh_token = create_refresh_token(
        data={"sub": str(user.id), "org_id": organization_id}
    )

    return Token(
        access_token=new_access_token,
        token_type="bearer",
        refresh_token=refresh_token
    )
