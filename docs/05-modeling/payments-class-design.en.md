# Payments Class Design

This module owns payment and refund financial outcomes. Orders owns the order and its preparation status.

## 1. `Payment`

**Proposed conceptual fields**
- `id: UUID`
- `order_id: FK(Order)` — proposed one aggregate Payment per Order
- `amount: Decimal`
- `currency: string`
- `status: PENDING | SUCCESS | FAILED | CANCELLED | UNKNOWN`
- `provider: string`
- `paid_at: datetime | null`
- `created_at`, `updated_at`

**Behaviors**
- `mark_pending()`
- `mark_success(provider_reference)`
- `mark_failed(reason)`
- `mark_unknown()`
- `can_refund()`

## 2. `PaymentAttempt`

**Proposed conceptual fields**
- `id: UUID`
- `payment_id: FK(Payment)`
- `attempt_number: integer`
- `provider_reference: string | null`
- `request_reference` or `idempotency_key: string`
- `status: INITIATED | REDIRECTED | VERIFYING | SUCCESS | FAILED | UNKNOWN`
- `request_payload_redacted: JSON | null`
- `response_payload_redacted: JSON | null`
- `created_at`, `updated_at`, `verified_at: datetime | null`

**Behaviors**
- `initiate()`
- `record_provider_response()`
- `verify()`
- `mark_success()` / `mark_failed()` / `mark_unknown()`

Secrets and sensitive card data must not be retained in stored payloads. Keep only the sanitized data required for financial reconciliation.

## 3. `Refund`

**Proposed conceptual fields**
- `id: UUID`
- `payment_id: FK(Payment)`
- `cancellation_request_id: FK(CancellationRequest) | null`
- `amount: Decimal`
- `status: PENDING | SUBMITTED | SUCCESS | FAILED | UNKNOWN`
- `provider_reference: string | null`
- `reason: string | null`
- `created_at`, `updated_at`, `completed_at: datetime | null`

**Behaviors**
- `submit()`
- `mark_success()`
- `mark_failed()`
- `mark_unknown()`

Partial refunds and the number of permitted refunds are still TBD.

## Relationships and Notes

- The current design proposes one logical Payment for each Order.
- A Payment may have multiple PaymentAttempts; a failed attempt does not necessarily create a new Payment.
- A Payment may have related Refund records; the multiple-refund policy needs a decision.
- Cancellation approval comes from Orders; Payments records the refund outcome.
- Payment success is recorded only after backend verification.
- Duplicate callbacks must be detected using a provider reference/idempotency key.

```mermaid
classDiagram
    class Payment {
      UUID id
      UUID order_id
      Decimal amount
      string currency
      string status
      string provider
      datetime paid_at
      mark_success()
      mark_failed()
      can_refund()
    }
    class PaymentAttempt {
      UUID id
      UUID payment_id
      int attempt_number
      string provider_reference
      string idempotency_key
      string status
      initiate()
      verify()
      mark_success()
    }
    class Refund {
      UUID id
      UUID payment_id
      Decimal amount
      string status
      string provider_reference
      submit()
      mark_success()
      mark_failed()
    }
    Payment "1" --> "1..*" PaymentAttempt
    Payment "1" --> "0..*" Refund
```

## Open Decisions

- Payment gateway selection and its Verify/Callback contract.
- Exact Payment–Order relationship and retry behavior.
- Timeout, expiration, and reconciliation policy.
- Partial-refund and multiple-refund policy.
- Final status names and allowed transitions.
