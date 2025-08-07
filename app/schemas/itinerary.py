from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel
from enum import Enum


class ItemCategory(str, Enum):
    ATTRACTION = "attraction"
    RESTAURANT = "restaurant"
    ACCOMMODATION = "accommodation"
    TRANSPORT = "transport"
    ACTIVITY = "activity"
    OTHER = "other"


class LocationData(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: Optional[str] = None
    place_id: Optional[str] = None


class ItineraryItemBase(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    location: Optional[LocationData] = None
    category: ItemCategory = ItemCategory.OTHER
    order_index: int


class ItineraryItemCreate(ItineraryItemBase):
    pass


class ItineraryItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[LocationData] = None
    category: Optional[ItemCategory] = None
    order_index: Optional[int] = None


class ItineraryItemResponse(ItineraryItemBase):
    id: UUID
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ItineraryReorderItem(BaseModel):
    id: UUID
    order_index: int


class ItineraryReorder(BaseModel):
    items: list[ItineraryReorderItem]