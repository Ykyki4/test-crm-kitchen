from typing import List, Optional

from sqlalchemy import func, or_, select

from src.models.models import Contact
from src.repositories.base import BaseRepository


class ContactRepository(BaseRepository):
    async def get_by_organization(self, organization_id: int, skip: int = 0, limit: int = 100,
                                  search: Optional[str] = None, owner_id: Optional[int] = None) -> List[Contact]:
        stmt = select(Contact).where(Contact.organization_id == organization_id)

        if search:
            stmt = stmt.where(
                or_(
                    Contact.name.ilike(f"%{search}%"),
                    Contact.email.ilike(f"%{search}%")
                )
            )

        if owner_id is not None:
            stmt = stmt.where(Contact.owner_id == owner_id)

        stmt = stmt.offset(skip).limit(limit)
        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def get_total_count(self, organization_id: int, search: Optional[str] = None,
                              owner_id: Optional[int] = None) -> int:
        stmt = select(Contact).where(Contact.organization_id == organization_id)

        if search:
            stmt = stmt.where(
                or_(
                    Contact.name.ilike(f"%{search}%"),
                    Contact.email.ilike(f"%{search}%")
                )
            )

        if owner_id is not None:
            stmt = stmt.where(Contact.owner_id == owner_id)

        result = await self._session.execute(select(func.count()).select_from(stmt.subquery()))
        return result.scalar_one()
