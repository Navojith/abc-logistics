from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.models.product import Product
from app.schemas import OrderCreate
from app.exceptions.custom_exceptions import (
    DuplicateProductError,
    InsufficientStockError,
    ProductNotFoundError,
    OrderNotFoundError,
    InvalidStatusTransitionError
)


class OrderService:
    """Service for order-related operations with concurrency control."""
    
    @staticmethod
    def create_order(db: Session, order_data: OrderCreate) -> Order:
        """
        Uses SELECT FOR UPDATE for row-level locking to prevent race conditions.
        """
        product_ids = [item.product_id for item in order_data.items]
        
        if len(product_ids) != len(set(product_ids)):
            raise DuplicateProductError("Duplicate product IDs in order items")

        # Lock products for update
        stmt = (
            select(Product)
            .where(Product.id.in_(product_ids))
            .with_for_update()
        )
        products = {p.id: p for p in db.scalars(stmt).all()}
        
        # Validate all products exist
        missing_ids = set(product_ids) - set(products.keys())
        if missing_ids:
            raise ProductNotFoundError(list(missing_ids)[0])
        
        # Validate stock availability
        for item in order_data.items:
            product = products[item.product_id]
            if product.stock_quantity < item.quantity:
                raise InsufficientStockError(
                    product_id=item.product_id,
                    requested=item.quantity,
                    available=product.stock_quantity
                )
        
        # Create order
        order = Order(status=OrderStatus.PENDING)
        db.add(order)
        db.flush()  # Get order ID without committing
        
        # Create order items and reduce stock
        for item in order_data.items:
            product = products[item.product_id]
            
            order_item = OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price_at_order=product.price
            )
            db.add(order_item)
            
            product.stock_quantity -= item.quantity
        
        db.commit()
        db.refresh(order)
        return order
    
    @staticmethod
    def get_order(db: Session, order_id: int) -> Order:
        order = db.get(Order, order_id)
        if not order:
            raise OrderNotFoundError(order_id)
        return order
    
    @staticmethod
    def update_order_status(
        db: Session,
        order_id: int,
        new_status: OrderStatus
    ) -> Order:
        order = OrderService.get_order(db, order_id)
        
        # Validate transition
        if not OrderStatus.can_transition(order.status, new_status):
            raise InvalidStatusTransitionError(order.status.value, new_status.value)
        
        order.status = new_status
        db.commit()
        db.refresh(order)
        return order