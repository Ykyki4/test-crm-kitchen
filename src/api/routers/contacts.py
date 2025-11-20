from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.user_jwt import get_current_user_with_org
from src.core.database import get_db
from src.repositories.contact import ContactRepository
from src.repositories.organization import OrganizationRepository
from src.schemas.auth import TokenData
from src.schemas.contact import ContactCreate, ContactListResponse, ContactResponse, ContactUpdate
from src.services.contact import ContactService

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.get("/", response_model=ContactListResponse)
async def get_contacts(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        search: Optional[str] = Query(None, min_length=1),
        owner_id: Optional[int] = Query(None),
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    contact_repo = ContactRepository(db)
    org_repo = OrganizationRepository(db)
    contact_service = ContactService(contact_repo, org_repo)

    contacts = await contact_service.get_contacts(
        organization_id=current_user.organization_id,
        skip=skip,
        limit=limit,
        search=search,
        owner_id=owner_id
    )

    total = await contact_repo.get_total_count(
        organization_id=current_user.organization_id,
        search=search,
        owner_id=owner_id
    )

    return ContactListResponse(
        contacts=contacts,
        total=total,
        page=skip // limit + 1,
        page_size=limit
    )


@router.post("/", response_model=ContactResponse)
async def create_contact(
        contact_data: ContactCreate,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    contact_repo = ContactRepository(db)
    org_repo = OrganizationRepository(db)
    contact_service = ContactService(contact_repo, org_repo)

    return await contact_service.create_contact(
        contact_data=contact_data,
        organization_id=current_user.organization_id,
        current_user_id=current_user.user_id
    )


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(
        contact_id: int,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    contact_repo = ContactRepository(db)
    org_repo = OrganizationRepository(db)
    contact_service = ContactService(contact_repo, org_repo)

    return await contact_service.get_contact(
        contact_id=contact_id,
        organization_id=current_user.organization_id
    )


@router.put("/{contact_id}", response_model=ContactResponse)
async def update_contact(
        contact_id: int,
        contact_data: ContactUpdate,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    contact_repo = ContactRepository(db)
    org_repo = OrganizationRepository(db)
    contact_service = ContactService(contact_repo, org_repo)

    return await contact_service.update_contact(
        contact_id=contact_id,
        contact_data=contact_data,
        organization_id=current_user.organization_id
    )


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contact(
        contact_id: int,
        current_user: TokenData = Depends(get_current_user_with_org()),
        db: AsyncSession = Depends(get_db)
):
    contact_repo = ContactRepository(db)
    org_repo = OrganizationRepository(db)
    contact_service = ContactService(contact_repo, org_repo)

    await contact_service.delete_contact(
        contact_id=contact_id,
        organization_id=current_user.organization_id
    )
