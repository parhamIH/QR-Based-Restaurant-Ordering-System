# Technology Decisions

## Selected MVP Stack

| Layer | Selection | Rationale |
|---|---|---|
| Frontend | React + Vite | Build the customer interface and staff panels as a responsive SPA/web application. |
| Backend | Django + Django REST Framework | Rapid API development and model/data management, with clear domain-module boundaries. |
| Database | PostgreSQL | Strong fit for relational data and order/payment transactions. |
| API | REST/JSON | A simple contract consumed by React. |
| Order status | Polling in the MVP | Simpler than WebSocket and adequate for status display with limited delay. |
| Local development | Docker Compose | Repeatable execution of the backend, frontend, and database. |

## Suggested Libraries and Options — Not Final Decisions

- `TanStack Query` for server state in React.
- JWT or Session authentication for staff; the final choice is open.
- Redis for caching, rate limits, or background tasks if a demonstrated need exists.
- Celery only if real background jobs require it; it is not mandatory at the start.
- OpenAPI for API documentation; the specific tool will be chosen during implementation.

## Why Microservices Were Not Selected

The MVP scope and expected team/operational load do not justify independently deploying every capability. Module boundaries will be preserved within one backend so they can be separated later if necessary, without introducing distributed-system complexity at the beginning.

## Considerations

- Exact Python, Django, DRF, Node, and PostgreSQL versions must be checked for compatibility and pinned in dependency files during Foundation work.
- Payment and SMS gateways must be evaluated separately based on the target environment, official documentation, sandbox, callbacks, and verification support.
- A technology choice should be changed only with its rationale and impact recorded in an ADR.
