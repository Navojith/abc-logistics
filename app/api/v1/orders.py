from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, limiter
from app.schemas import OrderCreate, OrderResponse, OrderStatusUpdate, ApiResponse, SuccessMessages
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post(
    "",
    response_model=ApiResponse[OrderResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order"
)
@limiter.limit("5/minute")
def create_order(
    request: Request,
    order: OrderCreate,
    db: Session = Depends(get_db)
) -> ApiResponse[OrderResponse]:
    """
    Create a new order with stock validation.
    """
    result = OrderService.create_order(db, order)
    return ApiResponse(
        data=OrderResponse.from_orm(result),
        message=SuccessMessages.ORDER_CREATED
    )


@router.get(
    "/{order_id}",
    response_model=ApiResponse[OrderResponse],
    summary="Get order details"
)
@limiter.limit("5/minute")
def get_order(
    request: Request,
    order_id: int,
    db: Session = Depends(get_db)
) -> ApiResponse[OrderResponse]:
    """Get order details including all items."""
    order = OrderService.get_order(db, order_id)
    return ApiResponse(
        data=OrderResponse.from_orm(order),
        message=SuccessMessages.ORDER_FETCHED
    )


@router.patch(
    "/{order_id}/status",
    response_model=ApiResponse[OrderResponse],
    summary="Update order status"
)
@limiter.limit("5/minute")
def update_order_status(
    request: Request,
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db)
) -> ApiResponse[OrderResponse]:
    """
    Update order status with validation.
    """
    order = OrderService.update_order_status(
        db,
        order_id,
        status_update.status
    )
    return ApiResponse(
        data=OrderResponse.from_orm(order),
        message=SuccessMessages.ORDER_UPDATED
    )