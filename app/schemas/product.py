from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal


class ProductBase(BaseModel):
    """Shared product fields."""
    name: str = Field(..., min_length=1, max_length=255, description="Product name")
    price: Decimal = Field(..., ge=0, decimal_places=2, description="Product price")


class ProductCreate(ProductBase):
    """Schema for creating a new product."""
    stock_quantity: int = Field(..., ge=0, description="Initial stock quantity")


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    name: str | None = Field(None, min_length=1, max_length=255)
    price: Decimal | None = Field(None, ge=0, decimal_places=2)
    stock_quantity: int | None = Field(None, ge=0)


class ProductResponse(ProductBase):
    """Schema for product responses."""
    id: int
    stock_quantity: int
    
    model_config = ConfigDict(from_attributes=True)