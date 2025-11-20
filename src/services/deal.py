from datetime import date
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy import func, select

from src.models.models import Contact, Deal
from src.repositories.activity import ActivityRepository
from src.repositories.contact import ContactRepository
from src.repositories.deal import DealRepository
from src.schemas.deal import DealCreate, DealUpdate
from src.utils.cache import cache


class DealService:
    def __init__(self, deal_repo: DealRepository, contact_repo: ContactRepository, activity_repo: ActivityRepository):
        self.deal_repo = deal_repo
        self.contact_repo = contact_repo
        self.activity_repo = activity_repo

    async def get_deals(self, organization_id: int, skip: int = 0, limit: int = 100,
                        status: Optional[List[str]] = None, min_amount: Optional[float] = None,
                        max_amount: Optional[float] = None, stage: Optional[str] = None,
                        owner_id: Optional[int] = None) -> List[Deal]:
        return await self.deal_repo.get_by_organization(
            organization_id, skip, limit, status, min_amount, max_amount, stage, owner_id
        )

    async def get_deal(self, deal_id: int, organization_id: int) -> Deal:
        deal = await self.deal_repo.get(Deal, deal_id)
        if not deal or deal.organization_id != organization_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deal not found in this organization"
            )
        return deal

    async def create_deal(self, deal_data: DealCreate, organization_id: int, current_user_id: int) -> Deal:
        # Проверяем, что контакт принадлежит той же организации
        contact = await self.contact_repo.get(Contact, deal_data.contact_id)
        if not contact or contact.organization_id != organization_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Contact does not belong to this organization"
            )

        deal = Deal(
            organization_id=organization_id,
            contact_id=deal_data.contact_id,
            owner_id=deal_data.owner_id or current_user_id,
            title=deal_data.title,
            amount=deal_data.amount,
            currency=deal_data.currency,
            status=deal_data.status,
            stage=deal_data.stage
        )

        # Очищаем кэш аналитики после создания сделки
        await cache.clear_pattern(f"analytics:deals:*:org:{organization_id}")

        return await self.deal_repo.create(deal)


    async def update_deal(self, deal_id: int, deal_data: DealUpdate, organization_id: int, current_user_id: int) -> Deal:
        deal = await self.get_deal(deal_id, organization_id)

        update_data = deal_data.dict(exclude_unset=True)

        # Проверка бизнес-правил
        if "status" in update_data and update_data["status"] == "won" and deal.amount <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot set status to 'won' with amount <= 0"
            )

        if "due_date" in update_data and update_data["due_date"] and update_data["due_date"] < date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Due date cannot be in the past"
            )

        # Проверка перехода стадии (упрощённая)
        if "stage" in update_data and update_data["stage"] != deal.stage:
            # Здесь можно добавить более сложную логику проверки перехода стадий
            # Для упрощения разрешаем переход в любую стадию
            pass

        updated_deal = await self.deal_repo.update(Deal, deal_id, **update_data)

        # Создаём активность при изменении статуса
        if "status" in update_data and update_data["status"] != deal.status:
            await self.activity_repo.create_activity(
                deal_id=deal_id,
                author_id=current_user_id,
                activity_type="status_changed",
                payload={
                    "old_status": deal.status,
                    "new_status": updated_deal.status
                }
            )

        # Создаём активность при изменении стадии
        if "stage" in update_data and update_data["stage"] != deal.stage:
            await self.activity_repo.create_activity(
                deal_id=deal_id,
                author_id=current_user_id,
                activity_type="stage_changed",
                payload={
                    "old_stage": deal.stage,
                    "new_stage": updated_deal.stage
                }
            )

        # Очищаем кэш аналитики после обновления сделки
        await cache.clear_pattern(f"analytics:deals:*:org:{organization_id}")

        return updated_deal


    async def delete_deal(self, deal_id: int, organization_id: int) -> bool:
        deal = await self.get_deal(deal_id, organization_id)

        # Очищаем кэш аналитики перед удалением сделки
        await cache.clear_pattern(f"analytics:deals:*:org:{organization_id}")

        return await self.deal_repo.delete(Deal, deal_id)


    async def get_deal_analytics(self, organization_id: int):
        # Проверяем кэш
        cache_key = f"analytics:deals:summary:org:{organization_id}"
        cached_result = await cache.get(cache_key)

        if cached_result:
            return cached_result

        summary = await self.deal_repo.get_summary_by_status(organization_id)
        won_average = await self.deal_repo.get_won_average(organization_id)
        new_deals_count = await self.deal_repo.get_new_deals_count(organization_id)

        summary_dict = {}
        total_amount_by_status = {}

        for status, count, total_amount in summary:
            summary_dict[status] = count
            total_amount_by_status[status] = float(total_amount) if total_amount else 0

        result = {
            "counts_by_status": summary_dict,
            "total_amount_by_status": total_amount_by_status,
            "average_won_amount": float(won_average) if won_average else 0,
            "new_deals_last_30_days": new_deals_count
        }

        # Сохраняем в кэш на 5 минут
        await cache.set(cache_key, result, expire=300)

        return result


    async def get_funnel_analytics(self, organization_id: int):
        # Проверяем кэш
        cache_key = f"analytics:deals:funnel:org:{organization_id}"
        cached_result = await cache.get(cache_key)

        if cached_result:
            return cached_result

        # Получаем все сделки по стадиям и статусам
        stmt = select(Deal.stage, Deal.status, func.count(Deal.id)).where(
            Deal.organization_id == organization_id
        ).group_by(Deal.stage, Deal.status)

        result = await self.deal_repo._session.execute(stmt)
        funnel_data = result.all()

        # Группируем по стадиям
        funnel = {}
        for stage, status, count in funnel_data:
            if stage not in funnel:
                funnel[stage] = {"total": 0}
            funnel[stage][status] = count
            funnel[stage]["total"] += count

        # Вычисляем конверсию (упрощённо)
        stages_order = ["qualification", "proposal", "negotiation", "closed"]
        for i in range(len(stages_order) - 1):
            current_stage = stages_order[i]
            next_stage = stages_order[i + 1]

            if current_stage in funnel and next_stage in funnel:
                current_total = funnel[current_stage]["total"]
                next_total = funnel[next_stage]["total"] if next_stage in funnel else 0

                if current_total > 0:
                    conversion = (next_total / current_total) * 100
                    funnel[next_stage]["conversion_from_previous"] = round(conversion, 2)

        # Сохраняем в кэш на 5 минут
        await cache.set(cache_key, funnel, expire=300)

        return funnel
