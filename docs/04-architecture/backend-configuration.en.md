# Backend Configuration with Django

## 1. Purpose

This document describes the initial Backend configuration of the QR-Based Restaurant Ordering System. The goal is to establish a maintainable, secure, and extensible foundation for the Backend.

## 2. Selected Technologies

| Technology | Purpose |
|---|---|
| Python 3.13 | Backend programming language |
| Django 5.2 LTS | Main Backend framework |
| Django REST Framework | REST API development |
| PostgreSQL | Relational database |
| python-dotenv | Environment variable loading |
| django-cors-headers | CORS management |
| Psycopg | PostgreSQL database adapter |

## 3. Django Project Structure

The Django project was created using:

```bash
django-admin startproject config .
```

Initial structure:

```text
backend/
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── manage.py
└── requirements.txt
```

### Why `config`?

The `config` package contains the main Django configuration and entry points.

Its responsibilities include:

- Main Django settings
- Root URL routing
- ASGI and WSGI configuration

A separate `core` package may be introduced for shared project functionality, while `apps` will contain business-domain applications.

## 4. Path Configuration

Two important paths are defined in `settings.py`:

- `BASE_DIR`: The Backend directory.
- `PROJECT_ROOT`: The repository root directory.

This separation allows environment files to remain at the repository root while Django configuration files stay inside the Backend directory.

## 5. Environment Variables

Environment variables are loaded from the root `.env` file using `python-dotenv`.

Example:

```python
load_dotenv(PROJECT_ROOT / ".env")
```

Sensitive values must not be hardcoded in source code.

Important variables include:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

The `.env` file must not be committed to Git. The `.env.example` file documents the required variables without exposing confidential values.

## 6. Security Configuration

Initial security-related settings include:

- Loading `SECRET_KEY` from the environment.
- Loading `DEBUG` from the environment.
- Configuring `ALLOWED_HOSTS`.
- Enabling Django security middleware.
- Enabling CSRF middleware.
- Restricting allowed CORS origins.

These are initial configuration measures and do not replace a dedicated production security review.

## 7. Database Configuration

PostgreSQL has been selected as the project's relational database.

The connection configuration is defined in Django's `DATABASES` setting, with credentials and connection parameters supplied through environment variables.

At the time of writing, Django is configured for PostgreSQL, but the actual database connection and initial migrations are still pending.

## 8. API and CORS Configuration

Django REST Framework has been added to `INSTALLED_APPS`.

CORS middleware is included to support communication between the React Frontend and Django Backend.

Allowed origins must be configured through environment variables.

## 9. Timezone Configuration

The Django timezone is controlled through the `DJANGO_TIME_ZONE` environment variable.

Timezone-aware datetime handling is enabled through `USE_TZ`.

The restaurant's operational timezone will be defined as part of the Restaurant Settings module.

## 10. Current Implementation Status

| Item | Status |
|---|---|
| Django project creation | Completed |
| Initial settings configuration | Completed |
| Environment variable management | Completed |
| PostgreSQL settings definition | Completed |
| Actual PostgreSQL connection | Pending |
| Database migrations | Pending |
| API testing | Pending |

## 11. Architectural Decision

Django's main configuration is kept separate from business logic. Business-domain applications will be developed as independent Django apps within the Modular Monolith architecture.