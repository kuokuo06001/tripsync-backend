from typing import Optional
from datetime import datetime, date
from uuid import UUID
from pydantic import BaseModel


class TodoItemBase(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None


class TodoItemCreate(TodoItemBase):
    assigned_to: Optional[UUID] = None


class TodoItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    assigned_to: Optional[UUID] = None
    completed: Optional[bool] = None
    due_date: Optional[date] = None


class TodoItemResponse(TodoItemBase):
    id: UUID
    assigned_to: Optional[UUID] = None
    completed: bool
    created_by: UUID
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True