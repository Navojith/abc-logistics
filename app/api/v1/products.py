from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session


from app.api.dependencies import get_db
from app.schemas import (
    ProductCreate,
    ProductResponse,
    PaginationParams,
    PaginatedResponse
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product"
)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """Create a new product with initial stock."""
    result = ProductService.create_product(db, product)
    return ProductResponse.model_validate(result)


@router.get(
    "",
    response_model=PaginatedResponse[ProductResponse],
    summary="List all products"
)
def list_products(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> PaginatedResponse[ProductResponse]:
    """List all products with pagination."""
    products, total = ProductService.list_products(
        db,
        page=pagination.page,
        page_size=pagination.page_size
    )
    
    product_responses = [ProductResponse.model_validate(p) for p in products]
    
    return PaginatedResponse.create(
        items=product_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Get product by ID"
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> ProductResponse:
    """Get a specific product by ID."""
    product = ProductService.get_product(db, product_id)
    return ProductResponse.model_validate(product)