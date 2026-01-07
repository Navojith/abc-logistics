from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import List, Tuple
from app.models.product import Product
from app.schemas import ProductCreate, ProductUpdate
from app.exceptions.custom_exceptions import ProductNotFoundError


class ProductService:
    """Service for product-related operations."""
    
    @staticmethod
    def create_product(db: Session, product_data: ProductCreate) -> Product:
        """Create a new product."""
        product = Product(**product_data.model_dump())
        db.add(product)
        db.commit()
        db.refresh(product)
        return product
    
    @staticmethod
    def get_product(db: Session, product_id: int) -> Product:
        """Get product by ID."""
        product = db.get(Product, product_id)
        if not product:
            raise ProductNotFoundError(product_id)
        return product
    
    @staticmethod
    def list_products(
        db: Session,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Product], int]:
        
        # Get total count
        count_stmt = select(func.count()).select_from(Product)
        total = db.scalar(count_stmt) or 0
        
        # Get paginated results
        offset = (page - 1) * page_size
        stmt = select(Product).offset(offset).limit(page_size).order_by(Product.id)
        products = list(db.scalars(stmt).all())
        
        return products, total
    
    @staticmethod
    def update_product(
        db: Session,
        product_id: int,
        product_data: ProductUpdate
    ) -> Product:
        """Update product fields."""
        product = ProductService.get_product(db, product_id)
        
        update_data = product_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        
        db.commit()
        db.refresh(product)
        return product