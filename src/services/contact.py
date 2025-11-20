from typing import List, Optional

from fastapi import HTTPException, status

from src.models.models import Contact
from src.repositories.contact import ContactRepository
from src.repositories.organization import OrganizationRepository
from src.schemas.contact import ContactCreate, ContactUpdate


class ContactService:
    def __init__(self, contact_repo: ContactRepository, org_repo: OrganizationRepository):
        self.contact_repo = contact_repo
        self.org_repo = org_repo

    async def get_contacts(self, organization_id: int, skip: int = 0, limit: int = 100,
                           search: Optional[str] = None, owner_id: Optional[int] = None) -> List[Contact]:
        return await self.contact_repo.get_by_organization(organization_id, skip, limit, search, owner_id)

    async def get_contact(self, contact_id: int, organization_id: int) -> Contact:
        contact = await self.contact_repo.get(Contact, contact_id)
        if not contact or contact.organization_id != organization_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contact not found in this organization"
            )
        return contact

    async def create_contact(self, contact_data: ContactCreate, organization_id: int, current_user_id: int) -> Contact:
        contact = Contact(
            organization_id=organization_id,
            owner_id=contact_data.owner_id or current_user_id,  # По умолчанию владелец - текущий пользователь
            name=contact_data.name,
            email=contact_data.email,
            phone=contact_data.phone
        )
        return await self.contact_repo.create(contact)

    async def update_contact(self, contact_id: int, contact_data: ContactUpdate, organization_id: int) -> Contact:
        contact = await self.get_contact(contact_id, organization_id)

        update_data = contact_data.dict(exclude_unset=True)
        if "owner_id" in update_data and update_data["owner_id"] is None:
            # Если передано None, не обновляем owner_id
            del update_data["owner_id"]

        return await self.contact_repo.update(Contact, contact_id, **update_data)

    async def delete_contact(self, contact_id: int, organization_id: int) -> bool:
        contact = await self.get_contact(contact_id, organization_id)

        # Проверяем, есть ли сделки у контакта
        if contact.deals:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot delete contact with active deals"
            )

        return await self.contact_repo.delete(Contact, contact_id)
