from fastapi import HTTPException, status


class InsufficientStockError(HTTPException):
    """Raised when product stock is insufficient for order."""
    
    def __init__(self, product_id: int, requested: int, available: int):
        detail = (
            f"Insufficient stock for product {product_id}. "
            f"Requested: {requested}, Available: {available}"
        )
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class ProductNotFoundError(HTTPException):
    """Raised when product is not found."""
    
    def __init__(self, product_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found"
        )


class OrderNotFoundError(HTTPException):
    """Raised when order is not found."""
    
    def __init__(self, order_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with id {order_id} not found"
        )


class InvalidStatusTransitionError(HTTPException):
    """Raised when attempting invalid status transition."""
    
    def __init__(self, current_status: str, new_status: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot transition from {current_status} to {new_status}"
        )

class DuplicateProductError(Exception):
    """Raised when duplicate product IDs are included in an order."""
    pass
