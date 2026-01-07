# Inventory & Order Management Service

A production-grade RESTful API for managing products and orders with robust stock management and concurrency control.

## Architecture

### Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy (with async capabilities)
- **Migrations**: Alembic
- **Testing**: Pytest with in-memory SQLite
- **Containerization**: Docker & Docker Compose
- **Orchestration**: kubernetes
- **Rate limiting**: SlowApi

### Design Principles

#### 1. **Layered Architecture**

```
├── API Layer (FastAPI routes)
│   └── Request validation, HTTP handling
├── Service Layer
│   └── Business logic, transactions
├── Model Layer (SQLAlchemy ORM)
│   └── Database entities, relationships
└── Schema Layer (Pydantic)
    └── Request/response validation
```

#### 2. **Concurrency Control**

- **SELECT FOR UPDATE**: Row-level locking prevents race conditions during stock updates
- **Transactional Integrity**: ACID-compliant order creation with automatic rollback on failure
- **Isolation Level**: Read Committed (PostgreSQL default) suitable for this use case

#### 3. **Database Design**

**Products Table**

- Tracks inventory with stock quantity constraints
- Check constraints ensure non-negative stock and prices
- Indexed for efficient lookups

**Orders Table**

- Status enum with validated state transitions
- Timestamp tracking for audit trails
- Cascade deletes to order_items

**Order_Items Table**

- Junction table with historical price tracking
- Maintains price integrity for historical reporting
- Foreign key constraints with proper cascade behavior

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### Running the Application

```bash
# Clone the repository
git clone <repository-url>
cd inventory-order-service

# Start all services
docker-compose up -d

# Check service health
curl http://localhost:8000/health

# Access API documentation
open http://localhost:8000/docs
```

The API will be available at `http://localhost:8000`

### Stopping Services

```bash
docker-compose down

# Remove volumes (deletes database data)
docker-compose down -v
```

## Running Tests

### With Docker

```bash
# Run all tests
docker-compose exec api pytest

# Run with coverage
docker-compose exec api pytest --cov=app --cov-report=html

# Run specific test file
docker-compose exec api pytest tests/test_orders.py -v
```

### Locally (without Docker)

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest

# Run with verbose output
pytest -v

# Run specific test
pytest tests/test_orders.py::test_create_order_success -v
```

---

## Kubernetes Setup (Minikube)

This project includes a Kubernetes setup to run the Inventory & Order Management API with Postgres using Minikube. Follow these steps to run it locally.

### Prerequisites

- Docker Desktop (or any Docker engine)
- Minikube
- kubectl

Create and add kubernetes secrets to: <code>k8s\secret.yaml</code>
Refer to <code>k8s\secret.yaml.example</code>

Make sure Minikube is installed and running:

bash
minikube start
end

---

### Use Minikube Docker Daemon

Build images inside Minikube so Kubernetes can access them:

```bash
minikube docker-env | Invoke-Expression
```

> Must be run every new terminal session before building the image.

---

### Build API Docker Image

```bash
docker build -t inventory-api:latest .
docker images | findstr inventory-api
```

---

### Apply Kubernetes Manifests

```bash
kubectl apply -f k8s/
kubectl get pods -w
```

You should see:

inventory-api-xxxx 1/1 Running
inventory-api-yyyy 1/1 Running
postgres-0 1/1 Running

---

### Access API

```bash
kubectl port-forward deployment/inventory-api 8000:8000
```

Now you can access the API at: http://localhost:8000

### 7️⃣ Cleanup

```bash
kubectl delete pods --all
minikube stop
```

---

## API Documentation

### Base URL

```
http://localhost:8000/docs
```

---

### Status Transitions

Valid order status transitions:

- `Pending` → `Shipped` Allowed
- `Pending` → `Cancelled` Allowed
- `Shipped` → (terminal state) Not Allowed
- `Cancelled` → (terminal state) Not Allowed

---

## Design Decisions & Trade-offs

### 1. **Price Snapshot in OrderItem**

**Decision**: Store `price_at_order` instead of referencing product price

**Rationale**:

- Maintains historical accuracy for financial reporting
- Product prices change over time
- Legal/audit requirements for invoice consistency

**Trade-off**: Slight data denormalization vs. data integrity

### 2. **Eager Loading with `selectin`**

**Decision**: Use `lazy="selectin"` for Order.items relationship

**Rationale**:

- Prevents N+1 query problem
- Single additional query to fetch all order items
- Better performance for typical use cases (viewing order details)

**Trade-off**: Slightly more data loaded vs. query efficiency

### 3. **Enum for Order Status**

**Decision**: Use SQLAlchemy Enum with Python Enum

**Rationale**:

- Type safety at application level
- Validated transitions in code
- Clear contract for valid statuses

**Trade-off**: Database enum (native_enum=False) for PostgreSQL compatibility

### 4. **Pagination Implementation**

**Decision**: Offset-based pagination with total count

**Rationale**:

- Simple, predictable pagination
- Frontend can display total pages
- Sufficient for typical inventory browsing

**Trade-off**: Performance degrades with large offsets (cursor-based would be better at scale)

### 5. **Error Handling Strategy**

**Decision**: Custom exceptions extending HTTPException

**Rationale**:

- Clear error types for different scenarios
- Proper HTTP status codes
- Consistent error response format
- Separation of business logic from HTTP concerns

## What Would Be Added with More Time

### High Priority

1. **Caching Layer**

   - Redis for product catalog
   - Cache invalidation on stock updates
   - Reduce database load for read-heavy operations

2. **Comprehensive Logging**

   - Structured logging (JSON format)
   - Request/response logging with correlation IDs
   - Performance metrics and slow query logging

3. **Background Tasks**
   - Async order processing with Celery
   - Email notifications for order status changes
   - Inventory alerts for low stock

### Medium Priority

5. **Enhanced Testing**

   - Load testing with Locust
   - Contract testing for API
   - Concurrency stress tests

6. **Observability**

   - Prometheus metrics
   - Grafana dashboards
   - Distributed tracing with OpenTelemetry

7. **Advanced Features**
   - Soft deletes for products
   - Order modification/cancellation with stock restoration
   - Bulk operations API
   - Inventory reservations (hold stock for cart)

### Nice to Have

8. **API Versioning Strategy**

   - URL versioning already in place
   - Add deprecation warnings
   - Backward compatibility layer

9. **Authentication & Authorization**

   - JWT-based auth
   - Role-based access control (RBAC)
   - API key management

10. **Database Optimization**
    - Database connection pooling tuning
    - Query performance analysis
    - Partitioning for large tables
