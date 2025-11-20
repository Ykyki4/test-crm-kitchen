from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.user_jwt import get_current_user_with_org
from src.core.database import get_db
from src.repositories.activity import ActivityRepository
from src.repositories.contact import ContactRepository
from src.repositories.deal import DealRepository
from src.schemas.auth import TokenData
from src.services.deal import DealService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/deals/summary")
async def get_deal_summary(
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    deal_repo = DealRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, ContactRepository(db), activity_repo)

    return await deal_service.get_deal_analytics(current_user.organization_id)


@router.get("/deals/funnel")
async def get_deal_funnel(
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    deal_repo = DealRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, ContactRepository(db), activity_repo)

    return await deal_service.get_funnel_analytics(current_user.organization_id)
