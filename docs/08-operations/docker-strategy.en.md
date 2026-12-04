# Docker Strategy

## Goal

Docker is used in the MVP to create a repeatable development environment and simplify service startup, not to introduce complex Production infrastructure.

## Proposed Minimal Compose Setup

Base services:

- `backend`: Django/DRF.
- `frontend`: React/Vite in development mode or a web server for the built application.
- `db`: PostgreSQL.

Conditional services:

- `redis`: only if there is a specific need for caching, distributed rate limiting, or a broker.
- `celery-worker` and `celery-beat`: only if real, persistent background jobs require them.

Redis and Celery are not mandatory at the start; add them only when supported by an actual need.

## Configuration Principles

- Persist PostgreSQL data in a volume.
- Keep secrets in a local `.env` file or Secret Manager; never commit `.env`.
- `.env.example` must contain variable names and non-sensitive example values only.
- Define health checks for the database and backend.
- Use hot reload in development and a separate build artifact for the final image.
- Run migrations in a controlled manner.

## Example Environment Variables

```dotenv
DJANGO_SETTINGS_MODULE=config.settings.dev
DJANGO_SECRET_KEY=change-me-locally
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgresql://app:app@db:5432/restaurant
POSTGRES_DB=restaurant
POSTGRES_USER=app
POSTGRES_PASSWORD=change-me
SMS_PROVIDER_API_KEY=
PAYMENT_PROVIDER_MERCHANT_ID=
```

These names are design examples; the final Settings structure and variable names will be selected during Foundation work. Do not put real secrets in `.env.example`.

## Not Yet Implemented

- Selecting image versions.
- Creating Dockerfiles.
- Creating `docker-compose.yml`.
- Defining development/Production Compose configurations.
- Production database backup and restore.
