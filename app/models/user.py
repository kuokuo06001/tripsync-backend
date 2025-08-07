from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from .base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    avatar_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)

    # Relationships
    created_trips = relationship("Trip", back_populates="creator")
    trip_memberships = relationship("TripMember", back_populates="user")
    created_itinerary_items = relationship("ItineraryItem", back_populates="creator")
    assigned_todos = relationship("TodoItem", foreign_keys="TodoItem.assigned_to", back_populates="assignee")
    created_todos = relationship("TodoItem", foreign_keys="TodoItem.created_by", back_populates="creator")
    assigned_packing_items = relationship("PackingItem", foreign_keys="PackingItem.assigned_to", back_populates="assignee")
    created_packing_items = relationship("PackingItem", foreign_keys="PackingItem.created_by", back_populates="creator")
    paid_expenses = relationship("Expense", back_populates="payer")
    expense_splits = relationship("ExpenseSplit", back_populates="user")
    outgoing_settlements = relationship("Settlement", foreign_keys="Settlement.from_user_id", back_populates="from_user")
    incoming_settlements = relationship("Settlement", foreign_keys="Settlement.to_user_id", back_populates="to_user")