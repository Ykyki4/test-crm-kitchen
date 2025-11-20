from typing import Any, Dict, Optional

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession


class BaseRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get(self, model_class, item_id: int):
        stmt = select(model_class).where(model_class.id == item_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list(self, model_class, skip: int = 0, limit: int = 100, filters: Optional[Dict[str, Any]] = None):
        stmt = select(model_class)

        if filters:
            for key, value in filters.items():
                if hasattr(model_class, key):
                    stmt = stmt.where(getattr(model_class, key) == value)

        stmt = stmt.offset(skip).limit(limit)
        result = await self._session.execute(stmt)
        return result.scalars().all()

    async def create(self, model_instance):
        self._session.add(model_instance)
        await self._session.commit()
        await self._session.refresh(model_instance)
        return model_instance

    async def update(self, model_class, item_id: int, **kwargs):
        stmt = update(model_class).where(model_class.id == item_id).values(**kwargs)
        await self._session.execute(stmt)
        await self._session.commit()

        # Возвращаем обновлённый объект
        return await self.get(model_class, item_id)

    async def delete(self, model_class, item_id: int):
        stmt = delete(model_class).where(model_class.id == item_id)
        await self._session.execute(stmt)
        await self._session.commit()
        return True
