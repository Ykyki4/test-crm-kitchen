from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.user_jwt import get_current_user
from src.core.database import get_db
from src.repositories.organization import OrganizationRepository
from src.schemas.auth import TokenData
from src.schemas.organization import OrganizationResponse
from src.services.organization import OrganizationService

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("/me", response_model=list[OrganizationResponse])
async def get_user_organizations(
        current_user: TokenData = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    org_repo = OrganizationRepository(db)
    org_service = OrganizationService(org_repo)

    organizations = await org_service.get_user_organizations(current_user.user_id)

    return organizations
