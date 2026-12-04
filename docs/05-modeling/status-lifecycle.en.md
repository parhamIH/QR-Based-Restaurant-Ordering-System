# Status Lifecycle and Transitions

This document separates the proposed lifecycles so that one generic status field does not mix unrelated concepts. Final names and transitions must be approved before status services are implemented.

## 1. Payment

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> SUCCESS: provider verified success
    PENDING --> FAILED: verified failure
    PENDING --> CANCELLED: provider/customer cancellation confirmed
    PENDING --> UNKNOWN: timeout or indeterminate result
    UNKNOWN --> SUCCESS: later reconciliation
    UNKNOWN --> FAILED: later reconciliation
```

`PaymentAttempt` records each attempt separately. If an Attempt fails while another retry is still allowed, Payment may remain `PENDING`; set `Payment.FAILED` only when the payment cycle is definitively closed.

`UNKNOWN` does not mean success and must not make an Order visible to the kitchen. After the provider's final result is known, the status is updated through an idempotent operation.

## 2. OrderItem — Preparation Status

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> PREPARING
    PREPARING --> READY
    READY --> COMPLETED
    QUEUED --> CANCELLED
    PREPARING --> CANCELLED: only if cancellation policy allows
```

- A status change must record the authorized actor and timestamp.
- Invalid transitions must be rejected.
- `COMPLETED` means actual handover; the authorized role is still TBD.
- If a correction/rollback policy is required, define it explicitly; do not allow arbitrary transitions implicitly.

## 3. `CancellationRequest`

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> APPROVED
    PENDING --> REJECTED
```

After a decision, a cancellation request must not be changed without an audit trail. A policy is required for repeat requests or multiple requests for one Order.

## 4. `Refund`

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> SUBMITTED
    SUBMITTED --> SUCCESS
    SUBMITTED --> FAILED
    SUBMITTED --> UNKNOWN
    UNKNOWN --> SUCCESS: reconciliation
    UNKNOWN --> FAILED: reconciliation
```

An approved CancellationRequest is not equivalent to a successful Refund.

## 5. `Notification`

Proposed general lifecycle:

`PENDING → SENDING → ACCEPTED → DELIVERED`

Or, on an error path:

`SENDING → FAILED / UNKNOWN`

- `ACCEPTED`: the provider accepted the request.
- `DELIVERED`: delivery confirmation was received.
- `UNKNOWN`: the provider result is unclear.
- Retry behavior must depend on the error type and provider capabilities.

## 6. `Order`

Order status must not merge Payment and Preparation into one ambiguous field. Proposed separation:

- Payment status is stored in `Payment`.
- Preparation status is primarily derived from OrderItems.
- Cancellation status belongs to `CancellationRequest`.
- If Order needs an aggregate `status` for queries/reports, derivation and synchronization rules must be explicit and tested.

**Proposed Order names:** `PENDING_PAYMENT`, `QUEUED`, `IN_PREPARATION`, `READY`, `COMPLETED`, `CANCELLATION_REQUESTED`, `CANCELLED`, `EXPIRED`. Order has no `PAID` state; successful payment is recorded in `Payment.status`. Final transition rules must be approved before implementation.

## 7. Transactional Note

Payment may succeed while the browser/backend response is delayed or fails. The source of truth is provider verification/reconciliation, not the UI state. Status events must be auditable by timestamp and actor/source.
