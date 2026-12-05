# Docker Strategy

## 1. Goal

Docker is used in the MVP to provide a reproducible development environment, manage infrastructure services, and simplify project startup.

The current goal is to establish simple and maintainable infrastructure for a Modular Monolith, not to introduce complex Production infrastructure or a Microservices architecture.

## 2. Current State and Target Infrastructure

### Current State

The current Compose file is:

`infra/docker/compose.yaml`

At present, this file defines only the PostgreSQL service.

| Component | Current status |
|---|---|
| PostgreSQL | Defined in Docker Compose and running |
| Redis | Selected in ADR-0008, but not yet added to Compose |
| Django Backend | Runs in a Python virtual environment on the host machine |
| React Frontend | Not yet defined as a Docker Compose service |
| Celery | Not selected; no current requirement has been established |

### Target Infrastructure

The following services are considered for completing the MVP infrastructure:

| Service | Responsibility | Status |
|---|---|---|
| `db` | Persistent PostgreSQL data storage | Running |
| `redis` | Temporary OTP state and rate limiting | Selected; Compose implementation pending |
| `backend` | Django and DRF execution | Currently runs outside Compose |
| `frontend` | React and Vite execution | Currently runs outside Compose |
| `celery-worker` | Background job execution | Conditional on future requirements |
| `celery-beat` | Scheduled job execution | Conditional on future requirements |

At this stage, adding Redis to Compose is the priority. Dockerizing the Backend and Frontend may be handled separately and is not required for Redis integration in the current development environment.

## 3. PostgreSQL Strategy

PostgreSQL is the system's primary persistent database.

Operational principles:

- PostgreSQL data must be stored in a persistent Docker volume.
- Removing or recreating a container must not accidentally delete database data.
- A health check must be defined for the database service.
- Host access to PostgreSQL in development must use port mapping restricted to `127.0.0.1`.
- Migrations must be executed in a controlled manner.
- Production backup and restore procedures must be designed separately.

## 4. Redis Strategy

Redis is selected for two specific MVP responsibilities:

1. Temporary storage of OTP challenge state.
2. Rate limiting by phone number and IP address.

### Data Storage Principles

- Redis is not the system's primary database.
- Persistent business data must not be stored in Redis.
- Raw OTP values must not be stored in Redis; an HMAC-SHA256-based digest is stored instead.
- TTL is used for automatic challenge expiration.
- OTP verification and consumption operations must be atomic.
- Redis does not replace PostgreSQL ORM models for persistent `OTPChallenge` records because no such model is introduced in the current design.

### Network Access

- In the current development setup, the Backend runs on the host machine; therefore, Redis must be accessible through a local port mapping restricted to `127.0.0.1`.
- The Redis port must not be published on all host interfaces or the public internet.
- If the Backend is moved into Docker, it should connect to Redis through the `redis` service name on the internal Compose network.
- Redis access-control and authentication settings must be defined before Production use.

### Lifecycle and Availability

- In the MVP, OTP data is temporary and is not treated as a permanent data source.
- Restarting Redis may invalidate active challenges, requiring the customer to request a new code.
- Temporary rate-limit counters may also be lost after a Redis restart; this behavior must be considered when designing security limits and Production operations.
- If Redis is unavailable, OTP authentication must stop with a controlled error.
- PostgreSQL must not be used as a fallback for temporary OTP state.

## 5. Celery and Background Job Strategy

Using Redis for OTP does not imply selecting Redis as the Celery message broker.

At present:

- Celery is not selected as mandatory MVP infrastructure.
- `celery-worker` and `celery-beat` should only be introduced when actual background-job requirements are demonstrated.
- Selecting a Celery broker requires a separate architectural decision.
- SMS delivery through Notifications should not be turned into a complex queue-based architecture without a demonstrated need.

## 6. Configuration and Security Principles

- Secrets must be stored in a local `.env` file or a Secret Manager.
- `.env` must never be committed to Git.
- `.env.example` must contain variable names and non-sensitive example values only.
- Docker image versions must be specified and pinned during implementation.
- Health checks must be defined for infrastructure services.
- Non-public services must not expose their ports to the public internet.
- Development and Production configurations must be separated.
- Migrations must be executed in a controlled manner.
- The OTP HMAC secret must be independent of Redis and must not be committed to Git.

## 7. Example Environment Variables

The following variable names follow the current project configuration contract. Example values must be replaced with the appropriate local environment settings.

```dotenv
APP_ENV=development

DJANGO_SECRET_KEY=replace-with-a-random-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_TIME_ZONE=UTC
DJANGO_USE_TZ=True

DB_NAME=restaurant_qr
DB_USER=restaurant_app
DB_PASSWORD=replace-with-a-local-database-password
DB_HOST=127.0.0.1
DB_PORT=5432

# Activate when the Redis service is implemented.
REDIS_URL=redis://127.0.0.1:6379/0

# Future SMS provider configuration
# SMS_PROVIDER=
# SMS_API_KEY=
# SMS_SENDER_ID=

# Future payment provider configuration
# PAYMENT_PROVIDER=
# PAYMENT_MERCHANT_ID=
# PAYMENT_API_KEY=
# PAYMENT_CALLBACK_URL=
```

`REDIS_URL` represents the proposed connection configuration for a Backend running on the host machine and connecting to local Redis. When the Backend is moved into Docker, the connection address must use the Redis service name on the internal Compose network.

Actual secret values must never be included in documentation or `.env.example`.

## 8. Remaining Implementation Tasks

- Add the Redis service to `infra/docker/compose.yaml`.
- Select and pin a Redis image version.
- Define Redis health checks and access-control settings.
- Finalize local port mapping according to the development environment.
- Activate `REDIS_URL` in the Backend configuration.
- Pin Python dependency and Docker image versions.
- Evaluate whether Dockerfiles are needed for the Backend and Frontend.
- Design Production PostgreSQL backup and restore procedures.
- Define Production Redis monitoring, availability, and security strategies.