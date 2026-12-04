# Orders Class Design

## 1. Order

**Responsibility:** Represents one independent purchase, preserves monetary snapshots, and manages the overall order lifecycle.

**Proposed fields**
- `id: UUID`
- `customer_id: FK(Customer)`
- `table_id: FK(RestaurantTable)`
- `order_number: string` (human-readable; generation strategy to be decided)
- `status: OrderStatus`
- `subtotal: Decimal(15, 0)` — Toman
- `total: Decimal(15, 0)` — Toman
- `currency: string = "TOMAN"` — application-level unit marker, not an ISO 4217 code
- `customer_note: text | null`
- `created_at`, `updated_at`

**Removed field:** `paid_at` is not stored on Order; the authoritative successful-payment time is `Payment.paid_at`.

**Behaviors**
- `calculate_totals()` (or calculation in a Domain/Application Service)
- `mark_pending_payment()`
- `mark_queued_after_verified_payment()`
- `request_cancellation()`
- `can_be_cancelled()` according to the final policy

**Rules**
- Every Checkout creates a new Order.
- Every Order has exactly one logical Payment, created in the same Checkout workflow with an amount equal to `Order.total`.
- Food/add-on name and price snapshots must remain independent from the current Catalog.
- An unpaid Order is never visible to the Kitchen.
- Financial status belongs to Payment; Order does not duplicate it with a parallel `PAID` state. After successful verification, Order moves to an operational state eligible for the Kitchen, such as `QUEUED`.

## 2. OrderItem

**Proposed fields**
- `id: UUID`
- `order_id: FK(Order)`
- `food_id: FK(Food)` for traceability, if the record is retained
- `food_name_snapshot: string`
- `unit_price_snapshot: Decimal(15, 0)` — Toman
- `quantity: positive integer`
- `line_total: Decimal(15, 0)` — Toman; calculated and snapshotted at Checkout
- `preparation_status: OrderItemStatus`
- `special_instructions: text | null`
- `created_at`, `updated_at`

**Behaviors**
- `calculate_line_total()` using Decimal
- `change_preparation_status(new_status)` with transition validation
- `mark_ready()` when the transition is valid

Two configurations of the same Food must create separate OrderItem rows. The Backend must not merge them automatically unless the entire configuration is identical and an explicit merge policy is approved.

## 3. OrderItemAddOn

**Proposed fields**
- `id: UUID`
- `order_item_id: FK(OrderItem)`
- `food_addon_id: FK(FoodAddOn)` for traceability, if the record is retained
- `addon_name_snapshot: string`
- `unit_price_snapshot: Decimal(15, 0)` — Toman
- `quantity: positive integer`
- `line_total: Decimal(15, 0)` — Toman

**Rules**
- Store the quantity for every selected add-on.
- Snapshot the price at order time.
- Add-ons are optional; an OrderItemAddOn row is not required.

## 4. CancellationRequest

**Proposed fields**
- `id: UUID`
- `order_id: FK(Order)`
- `requested_by: FK(Customer)`
- `reason: text | null`
- `status: PENDING | APPROVED | REJECTED`
- `reviewed_by: FK(StaffUser) | null`
- `reviewed_at: datetime | null`
- `decision_note: text | null`
- `created_at`, `updated_at`

**Behaviors**
- `approve(staff_user, note)`
- `reject(staff_user, note)`

The MVP permits at most one `PENDING` request per Order. Time/status eligibility for cancellation must be finalized before the policy is implemented.

## 5. Status History

### OrderStatusHistory
- `id`, `order_id`, `old_status`, `new_status`, `changed_by`, `reason`, `created_at`.

### OrderItemStatusHistory
- `id`, `order_item_id`, `old_status`, `new_status`, `changed_by`, `created_at`.

History is retained for audit and troubleshooting; the current status remains available on the main record.

## 6. Monetary and Snapshot Policy

- All amounts in this module are whole Toman values represented by Decimal with `max_digits=15`, `decimal_places=0`.
- `Order.subtotal` is the sum of food and add-on lines. The MVP has no additional charges, so `Order.total = Order.subtotal`.
- `Order.total` and `Payment.amount` must match when Payment is created and remain unchanged for that payment cycle after Checkout.
- The frontend does not submit prices; the Backend revalidates current prices and creates snapshots.
- Toman-to-provider-unit conversion belongs to the Payments Adapter, not Orders.

## 7. Initial Proposed Statuses

### Order

- `PENDING_PAYMENT`
- `QUEUED`
- `IN_PREPARATION` (if an aggregate item status is needed)
- `READY` (all required items are ready)
- `COMPLETED`
- `CANCELLATION_REQUESTED`
- `CANCELLED`
- `EXPIRED` (after the expiry policy is defined)

Successful financial status lives in `Payment.status`; Order does not repeat it as `PAID`.

### OrderItem

- `QUEUED`
- `PREPARING`
- `READY`
- `COMPLETED` (if per-item completion is needed)
- `CANCELLED` (if an item cancellation is approved)

Allowed transitions must be approved in a State Transition Table.

## 8. Class Diagram

```mermaid
classDiagram
    class Order {
      UUID id
      UUID customer_id
      UUID table_id
      string order_number
      OrderStatus status
      Decimal subtotal_toman
      Decimal total_toman
      string currency_TOMAN
      calculate_totals()
      mark_queued_after_verified_payment()
      request_cancellation()
    }
    class OrderItem {
      UUID id
      UUID order_id
      UUID food_id
      string food_name_snapshot
      Decimal unit_price_snapshot_toman
      int quantity
      Decimal line_total_toman
      OrderItemStatus preparation_status
      calculate_line_total()
      change_preparation_status()
    }
    class OrderItemAddOn {
      UUID id
      UUID order_item_id
      string addon_name_snapshot
      Decimal unit_price_snapshot_toman
      int quantity
      Decimal line_total_toman
    }
    class CancellationRequest {
      UUID id
      UUID order_id
      string status
      datetime created_at
      approve()
      reject()
    }
    Order "1" --> "1..*" OrderItem
    OrderItem "1" --> "0..*" OrderItemAddOn
    Order "1" --> "0..*" CancellationRequest
```

## 9. Checkout Transaction

Checkout should validate the Catalog, calculate exact amounts, and create Order/OrderItem/OrderItemAddOn plus the Payment inside one database transaction. Do not keep a long-running database transaction open during a gateway network request. Payment initiation occurs after commit through the Payment Adapter.
