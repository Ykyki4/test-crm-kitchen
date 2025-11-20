from datetime import datetime
from typing import List

from pydantic import BaseModel


class OrganizationBase(BaseModel):
    name: str


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(OrganizationBase):
    pass


class OrganizationResponse(OrganizationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class OrganizationMemberResponse(BaseModel):
    id: int
    organization_id: int
    user_id: int
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class OrganizationWithMembersResponse(OrganizationResponse):
    members: List[OrganizationMemberResponse]
