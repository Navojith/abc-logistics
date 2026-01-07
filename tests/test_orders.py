"""Tests for order endpoints with concurrency scenarios."""
import pytest
from fastapi import status
from app.models.product import Product


@pytest.fixture
def multiple_products(db_session):
    """Create multiple products for testing."""
    products = [
        Product(name="Product A", price=10.00, stock_quantity=5),
        Product(name="Product B", price=20.00, stock_quantity=3),
        Product(name="Product C", price=30.00, stock_quantity=10),
    ]
    for product in products:
        db_session.add(product)
    db_session.commit()
    for product in products:
        db_session.refresh(product)
    return products


def test_create_order_success(client, multiple_products):
    """Test successfully creating an order."""
    response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": multiple_products[0].id, "quantity": 2},
                {"product_id": multiple_products[1].id, "quantity": 1}
            ]
        }
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()["data"]
    assert data["status"] == "Pending"
    assert len(data["items"]) == 2
    assert "id" in data
    assert "created_at" in data


def test_create_order_insufficient_stock(client, sample_product):
    """Test creating order with insufficient stock."""
    response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": sample_product.id, "quantity": 100}
            ]
        }
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Insufficient stock" in response.json()["detail"]


def test_create_order_stock_reduction(client, sample_product, db_session):
    """Test that order creation properly reduces stock."""
    initial_stock = sample_product.stock_quantity
    
    response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": sample_product.id, "quantity": 3}
            ]
        }
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    
    # Verify stock was reduced
    db_session.refresh(sample_product)
    assert sample_product.stock_quantity == initial_stock - 3


def test_create_order_nonexistent_product(client):
    """Test creating order with non-existent product."""
    response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": 99999, "quantity": 1}
            ]
        }
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_create_order_duplicate_products(client, sample_product):
    """Test that duplicate product IDs in order are rejected."""
    response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": sample_product.id, "quantity": 1},
                {"product_id": sample_product.id, "quantity": 2}
            ]
        }
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_get_order(client, sample_product):
    """Test retrieving order details."""
    # Create order first
    create_response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": sample_product.id, "quantity": 2}
            ]
        }
    )
    order_id = create_response.json()["data"]["id"]
    
    # Get order
    response = client.get(f"/api/v1/orders/{order_id}")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()["data"]
    assert data["id"] == order_id
    assert len(data["items"]) == 1


def test_update_order_status(client, sample_product):
    """Test updating order status."""
    # Create order
    create_response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": sample_product.id, "quantity": 1}
            ]
        }
    )
    order_id = create_response.json()["data"]["id"]
    
    # Update to Shipped
    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "Shipped"}
    )
    
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["data"]["status"] == "Shipped"


def test_invalid_status_transition(client, sample_product):
    """Test that invalid status transitions are rejected."""
    # Create and ship order
    create_response = client.post(
        "/api/v1/orders",
        json={
            "items": [
                {"product_id": sample_product.id, "quantity": 1}
            ]
        }
    )
    order_id = create_response.json()["data"]["id"]
    
    client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "Shipped"}
    )
    
    # Try to cancel shipped order
    response = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "Cancelled"}
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Cannot transition" in response.json()["detail"]