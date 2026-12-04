# Payments Class Design

This module owns payment and refund outcomes. All internal Payments amounts are denominated in Toman and represented with Decimal. Provider-specific logic belongs only in the Gateway Adapter.

## 1. Payment

**Proposed conceptual fields**
- `id: UUID`
- `order_id: OneToOne(Order)` — exactly one logical Payment per Order
- `amount: Decimal(15, 0)` — Toman; equal to `Order.total` and immutable after creation
- `currency: string = "TOMAN"` — application-level unit marker
- `status: PENDING | SUCCESS | FAILED | CANCELLED | UNKNOWN`
- `provider: string` — selected Provider identifier
- `paid_at: datetime | null`
- `created_at`, `updated_at`

**Behaviors**
- `mark_pending()`
- `mark_success(provider_reference)` only after valid verification
- `mark_failed(reason)`
- `mark_unknown()`
- `can_refund()`

## 2. PaymentAttempt

Each actual payment initiation/retry creates a new row; multiple attempts remain attached to the same Payment.

**Proposed conceptual fields**
- `id: UUID`
- `payment_id: FK(Payment)`
- `attempt_number: positive integer` — unique together with `payment_id`
- `provider_reference: string | null` — unique within Provider scope, when supplied
- `idempotency_key: string` — unique within the system scope
- `provider_amount: Decimal(18, 0) | null` — integer amount sent to the Provider
- `provider_amount_unit: string | null` — such as `RIAL` or `TOMAN`, according to Provider documentation
- `status: INITIATED | REDIRECTED | VERIFYING | SUCCESS | FAILED | UNKNOWN`
- `request_payload_redacted: JSON | null`
- `response_payload_redacted: JSON | null`
- `created_at`, `updated_at`, `verified_at: datetime | null`

**Behaviors**
- `initiate()`
- `record_provider_response()`
- `verify()`
- `mark_success()` / `mark_failed()` / `mark_unknown()`

If an Attempt becomes `UNKNOWN`, query/reconcile it with the Provider before creating another Attempt; otherwise the customer may be charged twice.

Do not persist secrets or sensitive card data in stored payloads. Retain only sanitized data required for financial reconciliation.

## 3. Refund

The MVP supports full refunds only.

**Proposed conceptual fields**
- `id: UUID`
- `payment_id: OneToOne(Payment)` — at most one Refund per Payment
- `cancellation_request_id: OneToOne(CancellationRequest)` — at most one Refund per cancellation request
- `amount: Decimal(15, 0)` — Toman, equal to the full `Payment.amount`
- `provider_amount: Decimal(18, 0) | null` — converted amount for the Provider
- `provider_amount_unit: string | null`
- `idempotency_key: string`
- `status: PENDING | SUBMITTED | SUCCESS | FAILED | UNKNOWN`
- `provider_reference: string | null`
- `reason: string | null`
- `created_at`, `updated_at`, `completed_at: datetime | null`

**Behaviors**
- `submit()`
- `mark_success()`
- `mark_failed()`
- `mark_unknown()`

Approving a CancellationRequest does not mean the Refund succeeded. A timeout or unknown refund outcome must also be reconciled with the Provider; do not blindly retry.

## 4. MVP Relationships and Rules

- Each Order has exactly one Payment (`Order OneToOne Payment`).
- Each Payment can have zero or more PaymentAttempts; retries do not create a new Payment.
- Each Payment can have at most one full Refund.
- Each CancellationRequest can be associated with at most one Refund.
- `Payment.amount == Order.total`.
- `Refund.amount == Payment.amount`.
- All internal amounts use `DecimalField(max_digits=15, decimal_places=0)` and do not allow fractional Toman.
- `paid_at` is authoritative only on Payment; Order has no duplicate `paid_at`.
- A successful callback is recorded only after Backend verification.
- Duplicate callbacks, duplicate initiation requests, and repeated result processing must be idempotent.

## 5. Class Diagram

```mermaid
classDiagram
    class Payment {
      UUID id
      UUID order_id
      Decimal amount_toman
      string currency_TOMAN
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
      Decimal provider_amount
      string provider_amount_unit
      string status
      initiate()
      verify()
      mark_success()
    }
    class Refund {
      UUID id
      UUID payment_id
      UUID cancellation_request_id
      Decimal amount_toman
      Decimal provider_amount
      string provider_amount_unit
      string status
      submit()
      mark_success()
      mark_failed()
    }
    Payment "1" --> "0..*" PaymentAttempt
    Payment "1" --> "0..1" Refund
    CancellationRequest "1" --> "0..1" Refund
```

## 6. Gateway Adapter Contract

The Payments module uses an internal interface and a Provider-specific Adapter. Required operations include `create_payment`, `verify_payment`, `get_payment_status`, `request_refund`, and refund-status verification.

- Domain logic always works with Toman amounts.
- If the Provider documentation requires Rial, the Adapter multiplies the Toman amount by 10; if it requires Toman, the amount is unchanged.
- Persist the amount and unit sent for every Attempt, and verify against those same values.
- The browser Return URL is not proof of payment.
- Signature, Verify endpoint, Callback, amount limits, and Refund details must be taken from the selected Provider's official documentation.

See `money-and-gateway-design.en.md` for the complete monetary, API, and Adapter policy.
