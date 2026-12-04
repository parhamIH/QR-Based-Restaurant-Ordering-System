# Initial ERD (Entity Relationship Diagram)

This is an initial logical ERD. Exact table names, PK/FK types, audit fields, and deletion policies will be finalized when migrations are designed.

```mermaid
erDiagram
    CUSTOMER ||--o{ OTP_CHALLENGE : verifies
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
    ORDER ||--o| PAYMENT : paid_by
    PAYMENT ||--o{ PAYMENT_ATTEMPT : attempts
    PAYMENT ||--o{ REFUND : refunds
    STAFF_USER }o--o{ ROLE : assigned
    ROLE }o--o{ PERMISSION : grants
    NOTIFICATION ||--o{ NOTIFICATION_ATTEMPT : attempts
    NOTIFICATION_TEMPLATE ||--o{ NOTIFICATION : renders
```

## Proposed Constraints

- `FOOD_ADDON`: Unique(`food_id`, `addon_id`).
- `ORDER_ITEM`: `quantity > 0`, `unit_price_snapshot >= 0`.
- `ORDER_ITEM_ADDON`: `quantity > 0`, `unit_price_snapshot >= 0`.
- `FOOD`: `price >= 0`.
- `FOOD_ADDON`: `price >= 0`.
- `RESTAURANT_TABLE`: QR token is unique.
- `CUSTOMER`: normalized mobile number is unique.
- `PAYMENT_ATTEMPT`: provider reference is unique within the provider, if the provider supplies one.
- Payment callbacks must be matched against the provider/attempt identifier and recorded status.

## Historical Data and Deletion

- Prefer deactivating Category/Food/Table instead of hard-deleting entities used by historical orders.
- OrderItem must store title and amount snapshots; a foreign key to Food alone is insufficient for a historical invoice.
- Order and Payment are transactional data; deletion must be restricted and auditable.
- One Payment per Order is currently proposed. If the selected gateway requires multiple independent payment cycles, the model must be reviewed.

## Open Items

- Currency and Decimal precision.
- Whether multiple/partial refunds are supported.
- Lifecycle of unpaid orders and resource release.
- Personal-data retention and deletion policy.
