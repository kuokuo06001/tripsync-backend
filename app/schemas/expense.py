from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel
from enum import Enum


class ExpenseCategory(str, Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    ACCOMMODATION = "accommodation"
    ACTIVITY = "activity"
    SHOPPING = "shopping"
    OTHER = "other"


class SplitType(str, Enum):
    EQUAL = "equal"
    EXACT = "exact"
    PERCENTAGE = "percentage"


class SettlementStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ExpenseSplitBase(BaseModel):
    user_id: UUID
    amount: Decimal
    percentage: Optional[Decimal] = None


class ExpenseSplitCreate(ExpenseSplitBase):
    pass


class ExpenseSplitResponse(ExpenseSplitBase):
    id: UUID
    settled: bool
    settled_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ExpenseBase(BaseModel):
    title: str
    description: Optional[str] = None
    amount: Decimal
    currency_code: str
    category: ExpenseCategory = ExpenseCategory.OTHER
    split_type: SplitType = SplitType.EQUAL
    receipt_url: Optional[str] = None
    location: Optional[str] = None
    expense_date: date


class ExpenseCreate(ExpenseBase):
    splits: List[ExpenseSplitCreate]


class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[Decimal] = None
    currency_code: Optional[str] = None
    category: Optional[ExpenseCategory] = None
    split_type: Optional[SplitType] = None
    receipt_url: Optional[str] = None
    location: Optional[str] = None
    expense_date: Optional[date] = None
    splits: Optional[List[ExpenseSplitCreate]] = None


class ExpenseResponse(ExpenseBase):
    id: UUID
    paid_by: UUID
    splits: List[ExpenseSplitResponse]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SettlementBase(BaseModel):
    to_user_id: UUID
    amount: Decimal
    currency_code: str
    note: Optional[str] = None


class SettlementCreate(SettlementBase):
    pass


class SettlementUpdate(BaseModel):
    status: SettlementStatus
    note: Optional[str] = None


class SettlementResponse(SettlementBase):
    id: UUID
    from_user_id: UUID
    status: SettlementStatus
    created_at: datetime
    settled_at: Optional[datetime] = None

    class Config:
        from_attributes = True