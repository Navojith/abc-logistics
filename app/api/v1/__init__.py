from fastapi import APIRouter
from app.api.v1 import products, orders

api_router = APIRouter()
api_router.include_router(products.router)
api_router.include_router(orders.router)

__all__ = ["api_router"]