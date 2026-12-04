# ADR-0001: Select a Modular Monolith

- **Status:** Accepted
- **Date:** 2026-12-04 (recorded in the documentation set)

## Context

The system includes several related areas: customers, Catalog, tables, orders, payments, and notifications. These areas need clear responsibilities, but the MVP does not require independent deployment and operation of multiple services.

## Options

1. Monolith without module boundaries.
2. Modular Monolith.
3. Microservices.

## Decision

The backend will be implemented as one deployable Django application, while models, services, APIs, and tests are separated into domain modules.

## Rationale

- Lower operational cost than Microservices.
- Ability to keep checkout transactions straightforward.
- Easier development and debugging in the MVP.
- Current module boundaries can later provide a basis for service extraction.

## Consequences

- Data ownership and dependency rules between modules must be respected.
- Module integrity is not achieved by folders alone; internal services/APIs and tests are required.
- Services should be separated in the future only when a real need exists and a new ADR is recorded.
