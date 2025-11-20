from datetime import date
from typing import List, Optional

from sqlalchemy import select

from src.models.models import Task
from src.repositories.base import BaseRepository


class TaskRepository(BaseRepository):
    async def get_by_deal(self, deal_id: int, only_open: bool = False, due_before: Optional[date] = None,
                          due_after: Optional[date] = None) -> List[Task]:
        stmt = select(Task).where(Task.deal_id == deal_id)

        if only_open:
            stmt = stmt.where(Task.is_done == False)

        if due_before:
            stmt = stmt.where(Task.due_date <= due_before)

        if due_after:
            stmt = stmt.where(Task.due_date >= due_after)

        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def get_by_organization(self, organization_id: int, deal_id: Optional[int] = None, only_open: bool = False) -> \
    List[Task]:
        stmt = select(Task).join(Deal).where(Deal.organization_id == organization_id)

        if deal_id:
            stmt = stmt.where(Task.deal_id == deal_id)

        if only_open:
            stmt = stmt.where(Task.is_done == False)

        result = await self._session.execute(stmt)
        return result.scalars().all()
