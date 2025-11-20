from typing import List

from sqlalchemy import select

from src.models.models import Activity
from src.repositories.base import BaseRepository


class ActivityRepository(BaseRepository):
    async def get_by_deal(self, deal_id: int) -> List[Activity]:
        stmt = select(Activity).where(Activity.deal_id == deal_id).order_by(Activity.created_at.desc())
        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def create_activity(self, deal_id: int, author_id: int, activity_type: str, payload: dict) -> Activity:
        activity = Activity(
            deal_id=deal_id,
            author_id=author_id,
            type=activity_type,
            payload=payload
        )
        self._session.add(activity)
        await self._session.commit()
        await self._session.refresh(activity)
        return activity
