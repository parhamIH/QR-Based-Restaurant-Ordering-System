# Technology Decisions

## 1. Selected MVP Technology Stack

| Layer | Technology | Responsibility and Rationale |
|---|---|---|
| Frontend | React + Vite | Build responsive customer and staff web interfaces |
| Backend | Django + Django REST Framework | API development, model management, and business logic |
| Primary Database | PostgreSQL | Persistent relational and transactional data |
| Temporary State Store | Redis | Temporary OTP state and rate limiting |
| API | REST/JSON | Communication contract between frontend and backend |
| Order Status Updates | Polling | Order status updates in the MVP |
| Local Infrastructure | Docker Compose | Repeatable execution of development services |

## 2. PostgreSQL and Redis Responsibilities

### PostgreSQL

PostgreSQL is the primary database and source of truth for persistent system data.

The following data is stored in PostgreSQL:

- User accounts and identity information
- Catalog and menu data
- Tables and QR identifiers
- Orders and order items
- Payment transactions and refunds
- Notification records and delivery outcomes

### Redis

Redis is selected as the Temporary State Store for short-lived data and fast operational operations.

Its responsibilities include:

- Temporary OTP Challenge storage
- OTP HMAC digest storage
- Failed verification-attempt tracking
- Automatic expiration through TTL
- OTP resend cooldown management
- Rate limiting based on phone number and IP address

Redis does not replace PostgreSQL and is not used to store persistent business data.

### Rationale for Storage Separation

OTP data has a short lifetime and does not need to be retained as persistent operational records after expiration.

Redis supports automatic expiration, fast access, and atomic operations.

PostgreSQL, in contrast, is responsible for persistent data and relational data integrity.

## 3. Authentication Technologies

### Identity

The primary user model is implemented as a custom Django User Model based on `AbstractUser`.

The phone number is the primary user identifier and is required, unique, and stored in E.164 format.

### Customer Auth

Customer authentication uses phone-number-based OTP verification.

Current OTP policy:

- Code length: 6 digits
- Validity period: 120 seconds
- Resend cooldown: 60 seconds
- Maximum attempts per challenge: 5
- Delivery method: SMS

Temporary OTP state is stored in Redis. After successful verification, the phone verification timestamp is persisted in PostgreSQL.

### Token Strategy

Customer token issuance and refresh policies, as well as staff authentication, remain separate architectural decisions.

JWT selection, refresh behavior, token revocation, and frontend token storage must not be finalized without security evaluation.

## 4. Suggested Technologies and Open Decisions

- `TanStack Query` for server-state management in React.
- `Celery` for background jobs, only when a demonstrated need exists.
- `Celery Beat` for scheduled jobs, if required.
- `WebSocket` if Polling becomes insufficient for future requirements.
- An OpenAPI tool for API contract documentation.
- SMS Provider and Payment Gateway selection based on official documentation and sandbox capabilities.

Using Redis for OTP does not imply selecting it as the Celery message broker. That use case requires a separate architectural decision.

## 5. Why Microservices Were Not Selected

Within the MVP scope, operational complexity and independent deployment requirements do not justify splitting modules into separate services.

Each domain therefore maintains its own module boundaries and responsibilities while running within a shared Modular Monolith backend.

Redis is a shared infrastructure service and does not turn Customer Auth into an independently deployed microservice.

## 6. Operational and Security Considerations

- Python, Django, DRF, PostgreSQL, and Redis versions must be specified and pinned in dependency and infrastructure files.
- Django secrets, HMAC keys, and service credentials must never be committed to Git.
- Redis must only be accessible from trusted networks.
- If Redis is unavailable, OTP authentication must fail with a controlled error; it must not fall back to PostgreSQL.
- PostgreSQL data must be stored in a persistent volume.
- OTP expiration must be enforced using trusted server time and Redis TTL.
- Payment callbacks and financial operations must be validated on the backend and handled idempotently.
- SMS and payment providers must be evaluated using their official documentation, sandbox, verification, callback, and operational constraints.
- Production backup, high availability, monitoring, and security configurations require separate design.

## 7. Related ADRs

- ADR-0001: Modular Monolith
- ADR-0002: React + Django/DRF + PostgreSQL
- ADR-0003: Successful Payment Before Kitchen Visibility
- ADR-0005: Persistent Customer Account with OTP
- ADR-0006: Toman as Internal Monetary Unit and Payment Gateway Adapter
- ADR-0007: Custom User Model
- ADR-0008: Redis for OTP and Rate Limiting