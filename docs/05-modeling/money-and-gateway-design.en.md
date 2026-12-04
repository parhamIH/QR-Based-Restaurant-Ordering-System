# Money, Decimal Precision, and Payment Gateway Design

- **Status:** Accepted for internal monetary rules; the actual provider selection remains open.
- **Internal unit:** Toman (`TOMAN`)
- **Design version:** 0.4.0-financial-design

## 1. Monetary Unit Decision

All domain prices and monetary amounts are stored, calculated, and exposed by the internal API in **Toman**. The MVP does not support multiple currencies.

`TOMAN` is an application-level unit identifier. It must not be treated as an official ISO 4217 currency code. If a provider requires Rial, conversion happens only at the payment-gateway Adapter boundary.

## 2. Storage Type and Precision

Although MVP amounts are restricted to whole Tomans, `Decimal` is required so financial calculations never use binary floating-point (`float`).

**Django field pattern for internal amounts:**

```python
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator

amount = models.DecimalField(
    max_digits=15,
    decimal_places=0,
    validators=[MinValueValidator(Decimal("0"))],
)
```

- Use `max_digits=15` and `decimal_places=0` for all internal Toman amounts.
- The maximum representable value under this contract is `999,999,999,999,999` Toman. A selected gateway may impose a much lower transaction limit.
- Negative amounts are not allowed. Add a database `CHECK amount >= 0` constraint for monetary fields as well.
- Fractional Toman values must be rejected; silent or implicit rounding is not allowed.
- Do not use `float` in Models, Serializers, Checkout calculations, or the Adapter. Read API decimal values as strings and convert them to `Decimal`.
- If a future tax, percentage, or discount calculation creates a fractional Toman amount, approve a separate rounding policy with explicit tests. The MVP has no such calculation.

## 3. Monetary Fields by Module

All fields below are Toman amounts and use the `DecimalField(max_digits=15, decimal_places=0)` pattern:

| Model | Field | Meaning |
|---|---|---|
| `Food` | `price` | Current food price |
| `FoodAddOn` | `price` | Add-on price for that food |
| `Order` | `subtotal`, `total` | Sum of order lines and final order amount |
| `OrderItem` | `unit_price_snapshot`, `line_total` | Food unit-price snapshot and line amount |
| `OrderItemAddOn` | `unit_price_snapshot`, `line_total` | Add-on unit-price snapshot and add-on line amount |
| `Payment` | `amount` | Final amount due for the Order |
| `Refund` | `amount` | Requested/refunded amount; equal to the full Payment amount in the MVP |

Snapshots are read from the Catalog by the Backend during Checkout. Later changes to the current menu must not change an existing Order, Payment, or historical invoice.

At Payment creation time, `Order.total` must equal `Payment.amount`. These values are immutable for that payment cycle after Checkout. Cart changes happen before Checkout; a material change afterwards requires a new order cycle.

The MVP has no service fee, tax, discount, or delivery charge; therefore `total = subtotal`. Adding any such item requires separately defined fields and calculation rules.

## 4. Calculation and Validation Policy

1. The frontend submits food identifiers, quantities, and add-on identifiers/quantities only. It must not submit an authoritative price or `total`.
2. During Checkout, the Backend revalidates the current price and availability of every Food and FoodAddOn.
3. All multiplication and addition use `Decimal`.
4. Food and add-on quantities must be positive integers.
5. Monetary snapshots, Order, and the initial Payment are persisted within a database transaction boundary. Do not hold a long-running database transaction open while making a network call to the gateway.
6. Invalid values, negative amounts, fractional Toman values, and values exceeding `max_digits` must be rejected before persistence or gateway submission.

## 5. API Money Contract

Money values are serialized in JSON as **numeric strings** so consumers do not parse them as binary floating-point numbers.

Example response:

```json
{
  "subtotal": "250000",
  "total": "275000",
  "currency": "TOMAN"
}
```

Contract rules:

- The OpenAPI type for a money field is `string`, with pattern `^[0-9]+$`; example: `"125000"`.
- `currency: "TOMAN"` is an application-level unit marker, not an official ISO 4217 code.
- The `POST /orders/checkout/` request body contains no monetary amount; it contains identifiers and quantities only.
- The Backend calculates the amount and returns the authoritative values.
- Do not use JavaScript `Number` or `parseFloat` for financial calculations in React. The frontend may format the string for display, but the server remains authoritative.
- OpenAPI money fields must state: “integer amount in Toman, serialized as a decimal string”.

## 6. Order, Payment, and PaymentAttempt Relationship

- Each `Order` has exactly one logical `Payment` created during Checkout (`OneToOne`). The Payment starts with `PENDING` status.
- A `Payment` can have zero `PaymentAttempt` rows before initiation and multiple attempts afterwards (`OneToMany`).
- A retry after a definitive failure creates another `PaymentAttempt` for the same Payment; it does not create another Payment.
- A repeated HTTP initiation request with the same `Idempotency-Key` must return or continue the existing Attempt.
- If an Attempt is `UNKNOWN`, reconcile its status with the Provider first. Do not create a new Attempt until the outcome is known.
- `Payment.amount` equals `Order.total` and is immutable after creation.
- `paid_at` is stored as the source of truth on `Payment`; remove the duplicate `Order.paid_at` field.
- Only after Backend verification succeeds may the Order transition from `PENDING_PAYMENT` to a kitchen-eligible state (currently `QUEUED`). Financial status remains in Payment; the Order enum does not duplicate it with a parallel `PAID` state.

### Important PaymentAttempt fields

- `attempt_number`: sequence number, unique within a Payment.
- `idempotency_key`: unique key for the payment-initiation request.
- `provider_reference`: provider-side reference; unique within the Provider when supplied.
- `provider_amount`: integer amount sent to the Provider, using `DecimalField(max_digits=18, decimal_places=0)`.
- `provider_amount_unit`: unit required by that Provider's official documentation, such as `RIAL` or `TOMAN`.
- `status`, `verified_at`, and sanitized request/response payloads for audit and troubleshooting.

Persisting the provider amount and unit on the Attempt is important: callbacks and reconciliation must be checked against the exact amount/unit sent for that Attempt, not against mutable configuration that may have changed later.

## 7. Payment Gateway Boundary (Adapter)

The Payments module must not spread provider-specific logic across Views or Order Services. Define one internal interface/contract and a separate Adapter for the selected Provider.

Conceptual Adapter operations:

- `create_payment(...)`
- `verify_payment(...)`
- `get_payment_status(...)` for reconciliation
- `request_refund(...)`
- `verify_refund(...)` or retrieve refund status

The Application Service passes the Toman `Payment.amount` to the Adapter. The Adapter converts it according to the Provider's official documentation and persists the provider-side amount/unit on the PaymentAttempt.

### Toman-to-Rial conversion

If the Provider requires Rial:

```text
provider_amount = toman_amount * 10
```

If the Provider requires Toman, send the value unchanged. This is a scale-unit conversion, not a foreign-exchange conversion; it involves no exchange-rate service or rounding.

**Example:** `125,000 TOMAN` becomes `1,250,000 RIAL` for a gateway whose documented request unit is Rial. If the Provider documents another unit, implement that exact conversion in its Adapter. Until a gateway is selected, its request/response field names, signature rules, and actual amount unit remain TBD.

## 8. Secure Verification and Callbacks

1. The Backend creates the Attempt and persists the expected data first.
2. The Adapter sends the request using the persisted `provider_amount` and `provider_amount_unit`.
3. The browser Return URL only brings the user back to the UI; it is not proof of payment.
4. The Webhook/Callback must be validated using the Provider's official mechanism (signature, token, or server-to-server verification as documented by that Provider).
5. Transaction reference, amount, and unit must match the persisted Attempt.
6. Within a database transaction and concurrency control/locking, update Attempt and Payment to SUCCESS and make the Order kitchen-eligible exactly once.
7. Duplicate callbacks must be handled idempotently and must not create duplicate financial or Order transitions.
8. A timeout or ambiguous response results in `UNKNOWN`; query/reconcile status before retrying.

Signature details, Verify endpoint, provider IPs, timeout, transaction limits, and exact Callback payload cannot be specified until a gateway is selected and its official documentation is reviewed.

## 9. Refund Policy for the MVP

- After a `CancellationRequest` is approved, the Payments module creates a separate Refund.
- The MVP supports **full refunds only**: `Refund.amount = Payment.amount`.
- At most one Refund is allowed per Payment and at most one Refund per CancellationRequest.
- Refund amounts are stored in Toman; the Adapter converts the amount to the provider unit and stores `provider_amount`/`provider_amount_unit`.
- Cancellation approval does not mean the Refund has succeeded. Refund status is tracked independently until the Provider confirms it.
- Partial refunds and multiple refunds per Payment are out of MVP scope. If introduced later, constraints and refund-attempt handling must be redesigned.

## 10. Required Constraints

- All Toman amount fields: `>= 0` and `decimal_places=0`.
- `Payment.order_id`: Unique/OneToOne.
- `PaymentAttempt`: Unique(`payment_id`, `attempt_number`).
- `PaymentAttempt.idempotency_key`: unique in the agreed system scope.
- `PaymentAttempt.provider_reference`: unique within Provider scope, when present.
- `Refund.payment_id`: unique for the MVP.
- `Refund.cancellation_request_id`: unique for the MVP.
- Enforce `Payment.amount == Order.total` and `Refund.amount == Payment.amount` in the Application Service and tests; a simple cross-table Check Constraint cannot enforce these equalities.

## 11. Remaining Open Decisions

- Select the actual gateway Provider.
- Review that Provider's official documentation for amount unit, limits, signature, Verify, Callback, and Refund.
- Set timeout and expiry rules for pending Payments and unpaid Orders.
- Other non-financial open decisions, such as staff authentication.

The internal Toman unit, Decimal strategy, API representation, and Adapter boundary are no longer open decisions.
