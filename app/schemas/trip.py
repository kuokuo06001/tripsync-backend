from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel
from enum import Enum

from .user import UserProfile


class TripStatus(str, Enum):
    PLANNING = "planning"
    ACTIVE = "active"
    COMPLETED = "completed"


class TripMemberRole(str, Enum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"


class TripBase(BaseModel):
    name: str
    description: Optional[str] = None
    destination: str
    start_date: date
    end_date: date
    currency_code: str = "USD"
    budget: Optional[Decimal] = None


class TripCreate(TripBase):
    pass


class TripUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    destination: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    currency_code: Optional[str] = None
    budget: Optional[Decimal] = None
    status: Optional[TripStatus] = None


class TripMemberBase(BaseModel):
    role: TripMemberRole


class TripMemberCreate(BaseModel):
    user_id: UUID
    role: TripMemberRole = TripMemberRole.MEMBER


class TripMemberUpdate(BaseModel):
    role: TripMemberRole


class TripMemberResponse(BaseModel):
    id: UUID
    user: UserProfile
    role: TripMemberRole
    joined_at: datetime

    class Config:
        from_attributes = True


class TripResponse(TripBase):
    id: UUID
    status: TripStatus
    created_by: UUID
    created_at: datetime
    updated_at: datetime
    members: List[TripMemberResponse] = []

    class Config:
        from_attributes = True


class TripListResponse(BaseModel):
    id: UUID
    name: str
    destination: str
    start_date: date
    end_date: date
    status: TripStatus
    created_at: datetime

    class Config:
        from_attributes = True