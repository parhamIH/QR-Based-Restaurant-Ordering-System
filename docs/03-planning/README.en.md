# Planning and Delivery Roadmap

## Goal

Continue design only to the level required to start implementing the core ordering workflow without major ambiguity. Documentation will continue in parallel with implementation.

## Proposed Development Sequence

| Phase | Deliverable | Prerequisite |
|---|---|---|
| P0 — Requirements and scope baseline | Referencable FR/BR/NFR/Use Cases | Product decisions |
| P1 — Backend Foundation | Django, DRF, PostgreSQL, settings, health checks | P0 and Technology ADR |
| P2 — Customer Access | OTP Request/Verify and persistent Customer account | P1, SMS contract |
| P3 — Catalog | Category, Food, AddOn, and FoodAddOn API/Admin | P1 |
| P4 — Tables & Settings | Table/QR, business-hours and order-intake settings | P1 |
| P5 — Orders & Checkout | Order, OrderItem, snapshots, checkout validation | P2, P3, P4 |
| P6 — Payments | Payment, PaymentAttempt, verification/callback, idempotency | P5, gateway contract |
| P7 — Kitchen & Tracking | Paid-order queue, item statuses, customer display | P5, P6 |
| P8 — Management & Cancellation | Order management, cancellation, and Refund | P5, P6 |
| P9 — Frontend Integration & Hardening | Complete QR-to-READY flow, tests, and failure handling | Core phases |

## First Vertical Slice (Recommended)

To reach executable code quickly, start with a small vertical slice:

1. Start the backend and PostgreSQL.
2. Create the Category and Food models.
3. Return data from a public menu-list API.
4. Run one API/model test for the main path.

Customer OTP and checkout can then be added. This sequence allows the infrastructure and module organization to be tested in practice from the beginning.

## Criteria for Starting Implementation

- The MVP scope and actors are clear.
- Payment-before-kitchen and item-level status rules are established.
- The initial Order/Payment model and data ownership are defined.
- The main technology choices are known.
- Non-blocking open details are recorded as TBD.

The complete API contract, UI design, Redis/Celery decision, and all operational policies do not need to be finalized before coding begins.

## Work Management

Break work into small, testable issues. Each PR should state its goal, model/API changes, tests executed, and documentation impact. Branches should be short-lived and focused on one feature or fix.
