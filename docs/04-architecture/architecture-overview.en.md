# Architecture Overview

## 1. Architecture Style

The backend uses a **Modular Monolith**: a single deployable Django application organized into modules with explicit responsibilities and data ownership. In the MVP, each module is not a separately deployed microservice.

## 2. Main Components

- **React + Vite:** Customer, kitchen, and management interfaces.
- **Django + DRF:** Authentication, business logic, APIs, and access control.
- **PostgreSQL:** Primary source of transactional data.
- **Payment Gateway:** External payment service.
- **SMS Gateway:** External OTP delivery service.
- **Docker Compose:** Local development environment for the required services.

## 3. Communication View

```mermaid
flowchart LR
    Browser[Mobile/Desktop Browser\nReact + Vite] -->|HTTPS REST/JSON| API[Django + DRF]
    API --> DB[(PostgreSQL)]
    API -->|Create / Verify / Callback| PAY[Payment Gateway]
    API -->|Send OTP| SMS[SMS Gateway]
```

## 4. Logical Backend Boundaries

1. Staff Access
2. Customer Access
3. Catalog
4. Tables
5. Restaurant Settings
6. Orders
7. Payments
8. Notifications

`Checkout Workflow` is a use-case/application workflow that coordinates multiple modules; it is not necessarily a separate data-owning module. The Kitchen interface is an application area in the frontend, not a separate domain module. Manager is a role, not a module.

## 5. Cross-Module Flows

- Customer Access provides an authenticated customer identity to Orders.
- Catalog provides current Food and FoodAddOn data; Orders stores purchase snapshots.
- Tables resolves the table identified by the QR code.
- Restaurant Settings determines whether a new order may be accepted.
- Orders owns Order/OrderItem and preparation-status workflows.
- Payments owns payment and refund status.
- Notifications manages message submission and delivery-attempt outcomes; Customer Access owns OTP validity rules.

## 6. Dependency Rules

- Direct circular dependencies between modules are not allowed.
- Modules interact through explicit services or interfaces.
- Direct access to another module's tables must be limited and deliberate.
- Amount calculation and authorization checks belong on the backend; the frontend provides the user experience.
- Only a verified successful payment can make an order visible to the kitchen.

## 7. Open Architecture Decisions

- Session authentication or JWT for staff.
- Exact background-job approach; Celery/Redis is not yet a final decision.
- Polling interval and backoff policy.
- Production deployment and hosting strategy.
