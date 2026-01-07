from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session


from app.api.dependencies import get_db, limiter
from app.schemas import (
    ProductCreate,
    ProductResponse,
    PaginationParams,
    PaginatedResponse,
    ApiResponse,
    SuccessMessages
)
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])


@router.post(
    "",
    response_model=ApiResponse[ProductResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new product"
)
@limiter.limit("5/minute")
def create_product(
    request: Request,
    product: ProductCreate,
    db: Session = Depends(get_db)
) -> ApiResponse[ProductResponse]:
    """Create a new product with initial stock."""
    result = ProductService.create_product(db, product)
    return ApiResponse(
        data=ProductResponse.model_validate(result),
        message=SuccessMessages.PRODUCT_CREATED    
    )


@router.get(
    "",
    response_model=ApiResponse[PaginatedResponse[ProductResponse]],
    summary="List all products"
)
@limiter.limit("5/minute")
def list_products(
    request: Request,
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> ApiResponse[PaginatedResponse[ProductResponse]]:
    """List all products with pagination."""
    products, total = ProductService.list_products(
        db,
        page=pagination.page,
        page_size=pagination.page_size
    )
    
    product_responses = [ProductResponse.model_validate(p) for p in products]
    
    return ApiResponse(
        data=PaginatedResponse.create(
            items=product_responses,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size
        ),
        message=SuccessMessages.PRODUCT_LIST_FETCHED    
    )


@router.get(
    "/{product_id}",
    response_model=ApiResponse[ProductResponse],
    summary="Get product by ID"
)
@limiter.limit("5/minute")
def get_product(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db)
) -> ApiResponse[ProductResponse]:
    """Get a specific product by ID."""
    product = ProductService.get_product(db, product_id)
    return ApiResponse(
        data=ProductResponse.model_validate(product),
        message=SuccessMessages.PRODUCT_FETCHED
    )
