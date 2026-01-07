"""Tests for product endpoints."""
import pytest
from fastapi import status


def test_create_product(client):
    """Test creating a new product."""
    response = client.post(
        "/api/v1/products",
        json={
            "name": "Laptop",
            "price": 999.99,
            "stock_quantity": 50
        }
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()["data"]
    assert data["name"] == "Laptop"
    assert float(data["price"]) == 999.99
    assert data["stock_quantity"] == 50
    assert "id" in data


def test_create_product_invalid_stock(client):
    """Test creating product with negative stock fails."""
    response = client.post(
        "/api/v1/products",
        json={
            "name": "Invalid Product",
            "price": 10.00,
            "stock_quantity": -5
        }
    )
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_list_products(client, sample_product):
    """Test listing products with pagination."""
    response = client.get("/api/v1/products?page=1&page_size=10")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()["data"]
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert len(data["items"]) == 1


def test_get_product(client, sample_product):
    """Test getting a specific product."""
    response = client.get(f"/api/v1/products/{sample_product.id}")
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()["data"]
    assert data["id"] == sample_product.id
    assert data["name"] == sample_product.name


def test_get_nonexistent_product(client):
    """Test getting a product that doesn't exist."""
    response = client.get("/api/v1/products/99999")
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
