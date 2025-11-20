from datetime import datetime
from decimal import Decimal
from typing import List, Literal, Optional

from pydantic import BaseModel


class DealBase(BaseModel):
    title: str
    amount: Optional[Decimal] = None
    currency: Optional[str] = "USD"
    status: Optional[Literal["new", "in_progress", "won", "lost"]] = "new"
    stage: Optional[Literal["qualification", "proposal", "negotiation", "closed"]] = "qualification"


class DealCreate(DealBase):
    contact_id: int
    owner_id: Optional[int] = None


class DealUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[Decimal] = None
    currency: Optional[str] = None
    status: Optional[Literal["new", "in_progress", "won", "lost"]] = None
    stage: Optional[Literal["qualification", "proposal", "negotiation", "closed"]] = None
    contact_id: Optional[int] = None
    owner_id: Optional[int] = None


class DealResponse(DealBase):
    id: int
    organization_id: int
    contact_id: int
    owner_id: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DealListResponse(BaseModel):
    deals: List[DealResponse]
    total: int
    page: int
    page_size: int
