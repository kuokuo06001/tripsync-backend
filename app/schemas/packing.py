from typing import Optional
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel


class PackingItemBase(BaseModel):
    name: str
    category: str
    quantity: int = 1


class PackingItemCreate(PackingItemBase):
    assigned_to: Optional[UUID] = None


class PackingItemUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    quantity: Optional[int] = None
    assigned_to: Optional[UUID] = None
    packed: Optional[bool] = None


class PackingItemResponse(PackingItemBase):
    id: UUID
    assigned_to: Optional[UUID] = None
    packed: bool
    created_by: UUID
    created_at: datetime

    class Config:
        from_attributes = True