from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.auth.security import get_password_hash
from src.models.models import Organization, OrganizationMember, User
from src.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    async def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user_with_organization(self, email: str, password: str, name: str, organization_name: str) -> User:
        # Хешируем пароль
        hashed_password = get_password_hash(password)

        # Создаём пользователя
        user = User(email=email, hashed_password=hashed_password, name=name)
        self._session.add(user)
        await self._session.flush()  # Получаем ID пользователя

        # Создаём организацию
        organization = Organization(name=organization_name)
        self._session.add(organization)
        await self._session.flush()  # Получаем ID организации

        # Создаём связь пользователь-организация (владелец)
        org_member = OrganizationMember(
            organization_id=organization.id,
            user_id=user.id,
            role="owner"
        )
        self._session.add(org_member)

        await self._session.commit()
        await self._session.refresh(user)

        return user

    async def get_user_with_organization(self, user_id: int, organization_id: int) -> Optional[User]:
        stmt = select(User).join(OrganizationMember).where(
            User.id == user_id,
            OrganizationMember.organization_id == organization_id
        ).options(selectinload(User.organizations))

        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
