# ADR-0002: Select React, Django REST Framework, and PostgreSQL

- **Status:** Accepted
- **Date:** 2026-12-04 (recorded in the documentation set)

## Context

The frontend must provide a mobile-first customer experience and interfaces for staff/management. The backend is responsible for business logic, APIs, security, and transactions. The data is relational and contains transactional associations.

## Selected Option

- React + Vite for the frontend.
- Django + Django REST Framework for the backend.
- PostgreSQL for the database.
- REST/JSON for communication.

## Rationale

- Separation of the user interface from backend logic.
- PostgreSQL can model Order, OrderItem, Payment, and Catalog relationships.
- Django provides models, migrations, authentication, and admin tools.
- DRF exposes APIs that can be consumed by React.

## Consequences

- The API contract must be designed independently of React component structure.
- Backend pricing and validation are authoritative.
- Exact runtime and library versions will be finalized and pinned during Foundation work.
- Staff authentication and server-state management tools still require follow-up decisions.
