from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.user_jwt import get_current_user_with_org
from src.core.database import get_db
from src.repositories.activity import ActivityRepository
from src.repositories.contact import ContactRepository
from src.repositories.deal import DealRepository
from src.schemas.auth import TokenData
from src.schemas.deal import DealCreate, DealListResponse, DealResponse, DealUpdate
from src.services.deal import DealService

router = APIRouter(prefix="/deals", tags=["deals"])


@router.get("/", response_model=DealListResponse)
async def get_deals(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        status: Optional[List[str]] = Query(None),
        min_amount: Optional[float] = Query(None, ge=0),
        max_amount: Optional[float] = Query(None, ge=0),
        stage: Optional[str] = Query(None),
        owner_id: Optional[int] = Query(None),
        order_by: Optional[str] = Query("created_at"),
        order: Optional[str] = Query("desc"),
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    deal_repo = DealRepository(db)
    contact_repo = ContactRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, contact_repo, activity_repo)

    deals = await deal_service.get_deals(
        organization_id=current_user.organization_id,
        skip=skip,
        limit=limit,
        status=status,
        min_amount=min_amount,
        max_amount=max_amount,
        stage=stage,
        owner_id=owner_id
    )

    total = await deal_repo.get_total_count(
        organization_id=current_user.organization_id,
        status=status,
        min_amount=min_amount,
        max_amount=max_amount,
        stage=stage,
        owner_id=owner_id
    )

    return DealListResponse(
        deals=deals,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.post("/", response_model=DealResponse)
async def create_deal(
        deal_data: DealCreate,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    deal_repo = DealRepository(db)
    contact_repo = ContactRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, contact_repo, activity_repo)

    return await deal_service.create_deal(
        deal_data=deal_data,
        organization_id=current_user.organization_id,
        current_user_id=current_user.user_id
    )


@router.get("/{deal_id}", response_model=DealResponse)
async def get_deal(
        deal_id: int,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    deal_repo = DealRepository(db)
    contact_repo = ContactRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, contact_repo, activity_repo)

    return await deal_service.get_deal(
        deal_id=deal_id,
        organization_id=current_user.organization_id
    )


@router.patch("/{deal_id}", response_model=DealResponse)
async def update_deal(
        deal_id: int,
        deal_data: DealUpdate,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    deal_repo = DealRepository(db)
    contact_repo = ContactRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, contact_repo, activity_repo)

    return await deal_service.update_deal(
        deal_id=deal_id,
        deal_data=deal_data,
        organization_id=current_user.organization_id,
        current_user_id=current_user.user_id
    )


@router.delete("/{deal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deal(
        deal_id: int,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    deal_repo = DealRepository(db)
    contact_repo = ContactRepository(db)
    activity_repo = ActivityRepository(db)
    deal_service = DealService(deal_repo, contact_repo, activity_repo)

    await deal_service.delete_deal(
        deal_id=deal_id,
        organization_id=current_user.organization_id
    )
