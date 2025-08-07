from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from .base import Base


class PackingItem(Base):
    __tablename__ = "packing_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    trip_id = Column(UUID(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    quantity = Column(Integer, default=1)
    assigned_to = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    packed = Column(Boolean, default=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    trip = relationship("Trip", back_populates="packing_items")
    assignee = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_packing_items")
    creator = relationship("User", foreign_keys=[created_by], back_populates="created_packing_items")