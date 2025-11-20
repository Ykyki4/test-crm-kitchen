from typing import List, Optional

from sqlalchemy import and_, func, select

from src.models.models import Deal
from src.repositories.base import BaseRepository


class DealRepository(BaseRepository):
    async def get_by_organization(self, organization_id: int, skip: int = 0, limit: int = 100,
                                  status: Optional[List[str]] = None, min_amount: Optional[float] = None,
                                  max_amount: Optional[float] = None, stage: Optional[str] = None,
                                  owner_id: Optional[int] = None) -> List[Deal]:
        stmt = select(Deal).where(Deal.organization_id == organization_id)

        if status:
            stmt = stmt.where(Deal.status.in_(status))

        if min_amount is not None:
            stmt = stmt.where(Deal.amount >= min_amount)

        if max_amount is not None:
            stmt = stmt.where(Deal.amount <= max_amount)

        if stage:
            stmt = stmt.where(Deal.stage == stage)

        if owner_id is not None:
            stmt = stmt.where(Deal.owner_id == owner_id)

        stmt = stmt.offset(skip).limit(limit)
        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def get_total_count(self, organization_id: int, status: Optional[List[str]] = None,
                              min_amount: Optional[float] = None, max_amount: Optional[float] = None,
                              stage: Optional[str] = None, owner_id: Optional[int] = None) -> int:
        stmt = select(Deal).where(Deal.organization_id == organization_id)

        if status:
            stmt = stmt.where(Deal.status.in_(status))

        if min_amount is not None:
            stmt = stmt.where(Deal.amount >= min_amount)

        if max_amount is not None:
            stmt = stmt.where(Deal.amount <= max_amount)

        if stage:
            stmt = stmt.where(Deal.stage == stage)

        if owner_id is not None:
            stmt = stmt.where(Deal.owner_id == owner_id)

        result = await self._session.execute(select(func.count()).select_from(stmt.subquery()))
        return result.scalar_one()

    async def get_summary_by_status(self, organization_id: int):
        stmt = select(
            Deal.status,
            func.count(Deal.id).label('count'),
            func.sum(Deal.amount).label('total_amount')
        ).where(Deal.organization_id == organization_id).group_by(Deal.status)

        result = await self._session.execute(stmt)
        return result.all()

    async def get_won_average(self, organization_id: int):
        stmt = select(func.avg(Deal.amount)).where(
            and_(
                Deal.organization_id == organization_id,
                Deal.status == "won"
            )
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def get_new_deals_count(self, organization_id: int, days: int = 30):
        from datetime import datetime, timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        stmt = select(func.count(Deal.id)).where(
            and_(
                Deal.organization_id == organization_id,
                Deal.created_at >= cutoff_date
            )
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()
