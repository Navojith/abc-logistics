from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from decimal import Decimal
from typing import List
from app.exceptions.custom_exceptions import DuplicateProductError
from app.models.order import OrderStatus
from app.schemas.product import ProductResponse


class OrderItemCreate(BaseModel):
    """Schema for creating order items."""
    product_id: int = Field(..., gt=0, description="Product ID")
    quantity: int = Field(..., gt=0, description="Quantity to order")


class OrderItemResponse(BaseModel):
    """Schema for order item responses."""
    id: int
    product: ProductResponse
    quantity: int = Field(..., gt=0)
    price_at_order: Decimal = Field(..., ge=0, decimal_places=2)
    line_total: Decimal = Field(..., ge=0, decimal_places=2)

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_orm(cls, item):
        return cls(
            id=item.id,
            product=item.product,
            quantity=item.quantity,
            price_at_order=item.price_at_order,
            line_total=item.quantity * item.price_at_order,
        )


class OrderStatusUpdate(BaseModel):
    """Schema for updating order status."""
    status: OrderStatus = Field(..., description="New order status")

    @field_validator("status")
    @classmethod
    def validate_status(cls, status: OrderStatus) -> OrderStatus:
        return status


class OrderCreate(BaseModel):
    """Schema for creating an order."""
    items: List[OrderItemCreate] = Field(..., min_length=1, description="Order items")
    
    @field_validator('items')
    @classmethod
    def validate_unique_products(cls, items: List[OrderItemCreate]) -> List[OrderItemCreate]:
        """Ensure no duplicate product IDs in order."""
        product_ids = [item.product_id for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise DuplicateProductError("Duplicate product IDs in order items")
        return items
    

class OrderResponse(BaseModel):
    """Schema for order responses."""
    id: int
    created_at: datetime
    status: OrderStatus
    items: List[OrderItemResponse]
    total_amount: Decimal = Field(..., ge=0, decimal_places=2)

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_orm(cls, order):
        items = [OrderItemResponse.from_orm(item) for item in order.items]
        total_amount = sum((item.line_total for item in items), Decimal("0"))

        return cls(
            id=order.id,
            created_at=order.created_at,
            status=order.status,
            items=items,
            total_amount=total_amount,
        )
