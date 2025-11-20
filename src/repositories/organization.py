from typing import List, Optional

from sqlalchemy import select

from src.models.models import Organization, OrganizationMember
from src.repositories.base import BaseRepository


class OrganizationRepository(BaseRepository):
    async def get_user_organizations(self, user_id: int) -> List[Organization]:
        stmt = select(Organization).join(OrganizationMember).where(
            OrganizationMember.user_id == user_id
        )
        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def get_organization_member(self, organization_id: int, user_id: int) -> Optional[OrganizationMember]:
        stmt = select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id,
            OrganizationMember.user_id == user_id
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_organization_members(self, organization_id: int) -> List[OrganizationMember]:
        stmt = select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id
        ).options(selectinload(OrganizationMember.user))
        result = await self._session.execute(stmt)
        return result.scalars().all()
