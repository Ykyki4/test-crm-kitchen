from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel


class ActivityBase(BaseModel):
    type: Literal["comment", "status_changed", "task_created", "system"]
    payload: Optional[Dict[str, Any]] = None


class ActivityCreate(ActivityBase):
    pass


class ActivityResponse(ActivityBase):
    id: int
    deal_id: int
    author_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ActivityListResponse(BaseModel):
    activities: List[ActivityResponse]
    total: int
    page: int
    page_size: int
