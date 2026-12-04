# Financial and Domain ERD (Entity Relationship Diagram)

This logical ERD is the basis for migration design. Exact table names, PK/FK types, audit fields, indexes, and deletion policies must be reviewed during implementation.

```mermaid
erDiagram
    CUSTOMER o|--o{ OTP_CHALLENGE : associated_with
    CUSTOMER ||--o{ ORDER : places
    RESTAURANT_TABLE ||--o{ ORDER : identifies
    CATEGORY ||--o{ FOOD : groups
    FOOD ||--o{ FOOD_ADDON : allows
    ADDON ||--o{ FOOD_ADDON : available_as
    ORDER ||--|{ ORDER_ITEM : contains
    FOOD ||--o{ ORDER_ITEM : referenced_by
    ORDER_ITEM ||--o{ ORDER_ITEM_ADDON : selects
    FOOD_ADDON ||--o{ ORDER_ITEM_ADDON : snapshot_source
    ORDER ||--o{ ORDER_STATUS_HISTORY : records
    ORDER_ITEM ||--o{ ORDER_ITEM_STATUS_HISTORY : records
    ORDER ||--o{ CANCELLATION_REQUEST : receives
    ORDER ||--|| PAYMENT : has
    PAYMENT ||--o{ PAYMENT_ATTEMPT : attempts
    PAYMENT ||--o| REFUND : refunded_by
    CANCELLATION_REQUEST ||--o| REFUND : triggers
    STAFF_USER }o--o{ ROLE : assigned
    ROLE }o--o{ PERMISSION : grants
    STAFF_USER o|--o{ ORDER_STATUS_HISTORY : changes
    STAFF_USER o|--o{ ORDER_ITEM_STATUS_HISTORY : changes
    STAFF_USER o|--o{ CANCELLATION_REQUEST : reviews
    STAFF_USER o|--o{ RESTAURANT_SETTINGS : updates
    NOTIFICATION ||--o{ NOTIFICATION_ATTEMPT : attempts
    NOTIFICATION_TEMPLATE ||--o{ NOTIFICATION : renders
```

## 1. Final MVP Cardinalities

- Each `Order` has exactly one `Payment`; Payment is created with the Order during Checkout.
- Each `Payment` may have zero or more `PaymentAttempt` rows. Before payment initiation, no Attempt may exist.
- A retry after a definitive failure creates another Attempt for the same Payment.
- Each `Payment` can have at most one full `Refund`.
- Each `CancellationRequest` can have at most one Refund.
- The Customer relationship on `OTP_CHALLENGE` is optional; an OTP challenge may be created before a Customer account exists.

## 2. Data Constraints

### Catalog and Orders
- `FOOD_ADDON`: Unique(`food_id`, `addon_id`).
- `FOOD.price >= 0` and `FOOD_ADDON.price >= 0`.
- `ORDER_ITEM.quantity > 0`, `unit_price_snapshot >= 0`, `line_total >= 0`.
- `ORDER_ITEM_ADDON.quantity > 0`, `unit_price_snapshot >= 0`, `line_total >= 0`.
- All listed monetary values are whole Toman amounts stored with `DecimalField(max_digits=15, decimal_places=0)`.

### Payment and Refund
- `PAYMENT.order_id`: Unique/OneToOne.
- `PAYMENT.amount >= 0`, `max_digits=15`, `decimal_places=0`.
- `PAYMENT_ATTEMPT`: Unique(`payment_id`, `attempt_number`).
- `PAYMENT_ATTEMPT.idempotency_key`: unique within the system scope.
- `PAYMENT_ATTEMPT.provider_reference`: unique within Provider scope, when supplied.
- `PAYMENT_ATTEMPT.provider_amount`: `DecimalField(max_digits=18, decimal_places=0)`, stored with `provider_amount_unit`.
- `REFUND.payment_id`: unique for the MVP.
- `REFUND.cancellation_request_id`: unique for the MVP.
- `REFUND.amount == PAYMENT.amount` for a full refund; enforce this in the Application Service and tests.
- Also validate `PAYMENT.amount == ORDER.total` at creation time and in tests.

### Other Constraints
- `RESTAURANT_TABLE`: QR token is unique.
- `CUSTOMER`: normalized mobile number is unique.
- `STAFF_USER`, status history, and `RESTAURANT_SETTINGS.updated_by` provide the relevant optional/audit relationships.

## 3. Monetary Policy

- The internal unit for all amounts is **Toman**.
- Database amounts use Decimal; `float` is prohibited.
- Fractional Toman, negative amounts, and implicit rounding are prohibited.
- The API serializes money as a numeric string with `currency: "TOMAN"`.
- Conversion to Rial or another unit happens only in the Gateway Adapter according to the Provider documentation.
- `PaymentAttempt` and `Refund` persist the provider-side amount and unit for reconciliation.

See `money-and-gateway-design.en.md` and ADR-0006 for the full policy.

## 4. Historical Data and Deletion

- Prefer deactivating Category/Food/Table instead of hard-deleting records referenced by historical orders.
- OrderItem must preserve food and add-on name/amount snapshots; a Catalog foreign key alone is insufficient for a historical invoice.
- Order and Payment are transactional data; deletion must be restricted and auditable.
- Do not store `Order.paid_at`; the authoritative payment timestamp is `Payment.paid_at`.

## 5. Remaining Open Items

- Select the Provider and review its official Request/Verify/Callback/Refund contract.
- Provider amount limits and pending-payment timeout/expiry policy.
- Personal-data retention and deletion policy.
- Overnight business hours and other non-financial decisions already recorded in the documentation.
