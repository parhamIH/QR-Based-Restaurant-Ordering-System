# Proposed Project Structure

This is the proposed target structure and may evolve during development while preserving responsibility boundaries. The root folders `backend`, `frontend`, `infra`, `tests`, and `scripts` have already been created.

```text
QR-Based-Restaurant-Ordering-System/
├── backend/
│   ├── manage.py
│   ├── config/
│   │   ├── settings/
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── apps/
│   │   ├── staff_access/
│   │   ├── customer_access/
│   │   ├── catalog/
│   │   ├── tables/
│   │   ├── restaurant_settings/
│   │   ├── orders/
│   │   ├── payments/
│   │   └── notifications/
│   ├── common/
│   ├── tests/
│   ├── requirements/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── features/
│   │   │   ├── customer-auth/
│   │   │   ├── catalog/
│   │   │   ├── cart/
│   │   │   ├── checkout/
│   │   │   ├── orders/
│   │   │   ├── kitchen/
│   │   │   └── management/
│   │   ├── shared/
│   │   └── services/
│   ├── public/
│   └── package.json
├── infra/
│   ├── docker/
│   │   ├── backend.Dockerfile
│   │   └── frontend.Dockerfile
│   ├── scripts/
│   └── docker-compose.yml
├── tests/
│   ├── integration/
│   └── e2e/
├── scripts/
├── docs/
├── .env.example
├── .gitignore
├── .dockerignore
├── CHANGELOG.md
└── README.md
```

## Backend Organization Rules

- Each Django app should contain its own models, services, API/serializers, URLs, admin configuration, and tests.
- A simple Django structure is sufficient initially; layering must not become unnecessarily complex for aesthetic reasons.
- Core checkout, payment verification, and status-transition logic should live in application/domain services rather than only in a Serializer or View.
- `common` should contain genuinely shared capabilities, not unrelated accumulated logic.

## Frontend Rules

- Organize the frontend by feature.
- TanStack Query may manage server state; cart selection/state remains in React.
- The API client and reusable components belong in `shared`.
- Kitchen and Management are functional areas of the frontend and do not necessarily need separate projects.

## Note

Exact app names, multi-environment settings, test runner, and frontend libraries will be finalized when the Foundation is created.
