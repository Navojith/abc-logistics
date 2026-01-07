from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum as PyEnum
from app.database import Base


class OrderStatus(str, PyEnum):
    PENDING = "Pending"
    SHIPPED = "Shipped"
    CANCELLED = "Cancelled"
    
    @classmethod
    def can_transition(cls, from_status: str, to_status: str) -> bool:
        """Validate if status transition is allowed."""
        transitions = {
            cls.PENDING: [cls.SHIPPED, cls.CANCELLED],
            cls.SHIPPED: [],  # Terminal state
            cls.CANCELLED: []  # Terminal state
        }
        return to_status in transitions.get(from_status, [])


class Order(Base):
    """Order entity with status tracking."""
    
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    status = Column(
        SQLEnum(OrderStatus, native_enum=False, length=20),
        nullable=False,
        default=OrderStatus.PENDING
    )
    
    # Relationships
    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin"  # Eager loading to avoid N+1
    )
    
    def __repr__(self) -> str:
        return f"<Order(id={self.id}, status='{self.status}', items={len(self.items)})>"