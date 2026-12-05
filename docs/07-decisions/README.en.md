# Architecture Decision Records

Each ADR records an architectural decision, including its context, status, selected approach, and consequences.

| ADR | Decision | Status |
|---|---|---|
| 0001 | Modular Monolith for the backend | Accepted |
| 0002 | React + Django/DRF + PostgreSQL | Accepted |
| 0003 | Successful payment before kitchen visibility | Accepted |
| 0004 | Polling for order-status updates in the MVP | Proposed |
| 0005 | Persistent Customer account with OTP | Accepted |
| 0006 | Toman as the internal monetary unit and Payment Gateway Adapter | Accepted |
| 0007 | Custom User Model | Accepted |
| 0008 | Redis for OTP and Rate Limiting | Accepted |

## Decision Relationships

- ADR-0005 defines persistent customer accounts and OTP authentication.
- ADR-0007 defines the shared user identity model in Django.
- ADR-0008 defines temporary OTP storage and rate-limiting behavior.
- PostgreSQL remains the source of truth for persistent data, while Redis stores temporary state.

## Open Decisions

- Staff authentication method (Session or JWT).
- Polling interval and backoff policy.
- Background-job solution, if required.
- Payment Gateway and SMS Provider selection.
- Pending-payment expiration policy.
- Business-hours behavior across midnight.