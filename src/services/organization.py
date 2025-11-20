from typing import List

from fastapi import HTTPException, status

from src.models.models import OrganizationMember
from src.repositories.organization import OrganizationRepository


class OrganizationService:
    def __init__(self, org_repo: OrganizationRepository):
        self.org_repo = org_repo

    async def get_user_organizations(self, user_id: int) -> List:
        return await self.org_repo.get_user_organizations(user_id)

    async def check_user_permission(self, user_id: int, organization_id: int,
                                    required_roles: List[str] = None) -> OrganizationMember:
        org_member = await self.org_repo.get_organization_member(organization_id, user_id)

        if not org_member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User does not belong to this organization"
            )

        if required_roles and org_member.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required: {required_roles}, got: {org_member.role}"
            )

        return org_member
