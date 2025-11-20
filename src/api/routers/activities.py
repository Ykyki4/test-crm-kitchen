from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.user_jwt import get_current_user_with_org
from src.core.database import get_db
from src.repositories.activity import ActivityRepository
from src.repositories.contact import ContactRepository
from src.repositories.deal import DealRepository
from src.schemas.activity import ActivityCreate, ActivityListResponse, ActivityResponse
from src.schemas.auth import TokenData
from src.services.deal import DealService

router = APIRouter(prefix="/deals/{deal_id}/activities", tags=["activities"])


@router.get("/", response_model=ActivityListResponse)
async def get_activities(
        deal_id: int,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    activity_repo = ActivityRepository(db)
    deal_repo = DealRepository(db)
    activity_service = DealService(deal_repo, ContactRepository(db), activity_repo)

    # Проверяем, что сделка принадлежит организации
    await activity_service.get_deal(
        deal_id=deal_id,
        organization_id=current_user.organization_id
    )

    activities = await activity_repo.get_by_deal(deal_id)
    total = len(activities)

    return ActivityListResponse(
        activities=activities,
        total=total,
        page=1,
        page_size=total
    )


@router.post("/", response_model=ActivityResponse)
async def create_activity(
        deal_id: int,
        activity_data: ActivityCreate,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    activity_repo = ActivityRepository(db)
    deal_repo = DealRepository(db)
    activity_service = DealService(deal_repo, ContactRepository(db), activity_repo)

    # Проверяем, что сделка принадлежит организации
    await activity_service.get_deal(
        deal_id=deal_id,
        organization_id=current_user.organization_id
    )

    # Разрешаем только комментарии через API
    if activity_data.type != "comment":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only 'comment' type activities can be created via this endpoint"
        )

    return await activity_repo.create_activity(
        deal_id=deal_id,
        author_id=current_user.user_id,
        activity_type=activity_data.type,
        payload=activity_data.payload
    )
