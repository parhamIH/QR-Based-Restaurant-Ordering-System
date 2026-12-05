# Project Structure

This document defines the current and target project structures.

The target structure may evolve during development, but changes must preserve module responsibility boundaries and the Modular Monolith architecture.

To avoid ambiguity, the implementation status of each part is explicitly described.

## 1. Current Backend Structure

The current Backend structure reflects the implemented files:

```text
backend/
├── apps/
│   ├── __init__.py
│   └── identity/
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── managers.py
│       ├── migrations/
│       ├── models.py
│       ├── tests.py
│       └── validators.py
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
└── requirements.txt
```

**Current status:**

- `identity` has been implemented and owns the shared `User` model.
- Django settings are currently maintained in a single `settings.py` file.
- `customer_auth` has not been created yet.
- Other domain applications will be introduced during subsequent development stages.
- Python dependencies are maintained in `requirements.txt`.

## 2. Target Backend Structure

The proposed structure for the completed Backend:

```text
backend/
├── apps/
│   ├── __init__.py
│   │
│   ├── identity/
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── managers.py
│   │   ├── models.py
│   │   ├── tests.py
│   │   └── validators.py
│   │
│   ├── customer_auth/
│   │   ├── migrations/
│   │   ├── apps.py
│   │   ├── services.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── serializers.py
│   │   └── tests/
│   │
│   ├── staff_access/
│   ├── catalog/
│   ├── tables/
│   ├── restaurant_settings/
│   ├── orders/
│   ├── payments/
│   └── notifications/
│
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── tests/
├── manage.py
└── requirements.txt
```

This is a target structure. Not all listed directories and files are required to exist in the current implementation.

### Backend Organization Rules

- Each Django App has a defined domain responsibility.
- Each App owns the models and data rules of its domain.
- Communication between modules should use clearly defined interfaces and services.
- Core business logic must not exist exclusively inside Views or Serializers.
- Complex application logic may be placed in `services.py` or an appropriate internal structure within its App.
- `common` should only be introduced when genuinely shared capabilities exist; it must not become a container for unrelated logic.
- The shared User model is defined only in `identity`.
- Customer Auth must not introduce a separate User model.
- Temporary OTP state is stored in Redis; no corresponding PostgreSQL ORM model is introduced.

### Application Responsibilities

| Django App | Responsibility |
|---|---|
| `identity` | Shared user identity and User model |
| `customer_auth` | Customer OTP authentication workflow |
| `staff_access` | Staff access control |
| `catalog` | Categories, foods, and add-ons |
| `tables` | Restaurant tables and QR |
| `restaurant_settings` | Restaurant settings and business hours |
| `orders` | Orders and item statuses |
| `payments` | Transactions and refunds |
| `notifications` | Message delivery and delivery outcomes |

## 3. Frontend Structure

The target Frontend structure follows Feature Organization:

```text
frontend/
├── public/
├── src/
│   ├── app/
│   │   ├── router/
│   │   └── providers/
│   │
│   ├── features/
│   │   ├── customer-auth/
│   │   ├── catalog/
│   │   ├── cart/
│   │   ├── checkout/
│   │   ├── orders/
│   │   ├── kitchen/
│   │   └── management/
│   │
│   ├── shared/
│   │   ├── components/
│   │   ├── hooks/
│   │   └── utilities/
│   │
│   └── services/
│       └── api/
│
├── package.json
└── vite.config.js
```

### Frontend Rules

- The main organization principle is feature-based, not merely file-type-based.
- `features` contains independent user-interface capabilities.
- `shared` contains genuinely reusable components and utilities.
- Backend communication is handled through an API Client.
- Server State may be managed with TanStack Query.
- Temporary cart-selection state is managed in React.
- Kitchen and Management are frontend functional areas and do not necessarily require separate projects.

## 4. Infrastructure Structure

The current Docker infrastructure structure:

```text
infra/
└── docker/
    └── compose.yaml
```

PostgreSQL is currently defined in the Compose file.

The target infrastructure structure:

```text
infra/
├── docker/
│   └── compose.yaml
└── scripts/
```

Required infrastructure services:

| Service | Responsibility | Status |
|---|---|---|
| PostgreSQL | Persistent data storage | Selected and running |
| Redis | Temporary OTP state and rate limiting | Selected; not yet added to Compose |
| Backend | Django and DRF execution | Under development |
| Frontend | React and Vite execution | Under development |

Redis is an infrastructure service. It must not be represented as a Django App or a domain module under `backend/apps/`.

In the development environment, local service access must be restricted and secured through appropriate network configuration.

## 5. Other Project Directories

```text
project-root/
├── backend/
├── frontend/
├── infra/
├── tests/
│   ├── integration/
│   └── e2e/
├── scripts/
├── docs/
├── .env
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

- `tests/`: Integration and End-to-End tests that are not limited to a single App's internal structure.
- `scripts/`: Development and operational helper scripts.
- `docs/`: Requirements, architecture, design, and decision documentation.
- `.env`: Local environment configuration and secrets; it must not be committed to Git.
- `.env.example`: Example environment variables without confidential values.

## 6. Project Structure Principles

1. The directory structure must reflect actual responsibilities, not merely introduce folders for visual organization.

2. Every Django App must have a clear responsibility boundary.

3. Shared infrastructure such as Redis and PostgreSQL must not be confused with domain modules.

4. The current implementation and target structure must remain distinguishable in documentation.

5. Proposed directories and files should be introduced when the corresponding feature enters implementation, rather than being created solely to match the document.