# Architecture Overview

## 1. Architecture Style

The backend follows a **Modular Monolith** architecture.

It consists of a single deployable Django application organized into modules with explicit responsibilities and data ownership.

In the MVP, modules are not deployed as independent microservices. They run within a shared backend application.

## 2. Main System Components

| Component | Technology | Responsibility |
|---|---|---|
| Frontend | React + Vite | Customer, kitchen, and management interfaces |
| Backend | Django + DRF | APIs, business logic, and access control |
| Identity | Django Application | Shared user identity management |
| Database | PostgreSQL | Persistent and transactional data |
| Temporary State Store | Redis | Temporary OTP state and rate limiting |
| SMS Gateway | External Provider | SMS delivery |
| Payment Gateway | External Provider | Payment and refund processing |
| Infrastructure | Docker Compose | Local development services |

## 3. System Communication View

```mermaid
flowchart LR
    Browser[React + Vite] -->|HTTPS REST/JSON| API[Django + DRF]

    API --> DB[(PostgreSQL)]
    API --> REDIS[(Redis)]

    API -->|Payment Request / Verify| PAY[Payment Gateway]

    API --> NOTIFY[Notifications]
    NOTIFY --> SMS[SMS Gateway]

    IDENTITY[Identity] --> DB
    AUTH[Customer Auth] --> REDIS
    AUTH --> IDENTITY
    AUTH --> NOTIFY
```

## 4. Logical Backend Boundaries

### Identity

Responsible for maintaining the shared identity of system users.

- User Model management
- Phone number and identity information
- Account activation state
- Django Groups and Permissions support

### Customer Auth

Responsible for customer authentication through phone numbers and OTP.

- OTP requests and delivery
- OTP generation and verification
- Expiration and attempt management
- Authentication rate limiting
- Creating or retrieving a User after successful phone verification
- Issuing authentication credentials

Temporary OTP state and rate-limiting data are stored in Redis.

### Staff Access

Responsible for staff access and permissions.

- Staff access management
- Manager and Kitchen Staff roles
- Operation permission checks

The final staff authentication method will be defined during its dedicated design phase.

### Catalog

Owns current menu data, foods, prices, and add-ons.

### Tables

Owns restaurant tables and QR identifiers.

### Restaurant Settings

Manages business hours and new-order acceptance.

### Orders

Owns orders, order items, purchase snapshots, and preparation statuses.

### Payments

Owns payment transactions, payment attempts, and refunds.

### Notifications

Responsible for message delivery and delivery outcomes. It does not generate or verify OTP values.

## 5. Storage Responsibilities

### PostgreSQL — Persistent Storage

PostgreSQL stores persistent system data:

- User accounts and identity information
- Catalog and menu data
- Tables
- Orders and OrderItems
- Payments and Refunds
- Notification records and delivery outcomes

### Redis — Temporary State Storage

Redis stores temporary authentication state and operational data:

- OTP Challenges
- OTP HMAC digests
- Failed verification attempts
- OTP expiration through TTL
- Resend cooldowns
- Rate-limiting counters based on phone number and IP address

Redis is not the source of truth for persistent business data and does not replace PostgreSQL.

`OTPChallenge` is not implemented as a persistent Django ORM model in PostgreSQL.

## 6. Cross-Module Flows

- After successful phone verification, Customer Auth uses Identity to create or retrieve the User.
- Customer Auth stores temporary OTP state in Redis.
- Customer Auth uses Notifications to deliver SMS messages.
- Notifications manages delivery outcomes but does not determine OTP validity.
- Catalog provides current food and add-on data to Orders.
- Tables resolves the table identified by a QR code.
- Restaurant Settings determines whether a new order may be accepted.
- Orders manages orders and item preparation statuses.
- Payments manages financial outcomes and refunds.

## 7. Dependency Rules

- Direct circular dependencies between modules are not allowed.
- Modules communicate through explicit services and interfaces.
- Each module owns its domain logic and data.
- Redis is used only for temporary and operational state.
- PostgreSQL remains the source of truth for persistent system data.
- Authentication and validation logic run in the backend.
- Only a successfully verified payment can make an order eligible for the kitchen queue.

## 8. Open Architecture Decisions

- Staff authentication method (Session or JWT).
- Customer token strategy and refresh policy.
- Background-job solution.
- Polling interval and backoff policy.
- Production deployment, backup, and high-availability strategy.