from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.schemas import OrderCreate, OrderResponse, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order"
)
def create_order(
    order: OrderCreate,
    db: Session = Depends(get_db)
) -> OrderResponse:
    """
    Create a new order with stock validation.
    """
    result = OrderService.create_order(db, order)
    return OrderResponse.from_orm(result)


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Get order details"
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
) -> OrderResponse:
    """Get order details including all items."""
    order = OrderService.get_order(db, order_id)
    return OrderResponse.from_orm(order)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Update order status"
)
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db)
) -> OrderResponse:
    """
    Update order status with validation.
    """
    order = OrderService.update_order_status(
        db,
        order_id,
        status_update.status
    )
    return OrderResponse.from_orm(order)