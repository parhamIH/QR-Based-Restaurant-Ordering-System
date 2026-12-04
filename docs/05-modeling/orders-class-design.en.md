# Orders Class Design

## 1. `Order`

**Responsibility:** Record one independent purchase and retain its snapshots and overall status.

**Proposed fields**
- `id: UUID`
- `customer_id: FK(Customer)`
- `table_id: FK(RestaurantTable)`
- `order_number: string` (human-readable/display value; generation strategy TBD)
- `status: OrderStatus`
- `subtotal: Decimal`
- `total: Decimal`
- `currency: string` (final unit TBD)
- `customer_note: text | null`
- `created_at`, `updated_at`, `paid_at: datetime | null`

**Behaviors**
- `calculate_totals()` (or perform the calculation in a Domain/Application Service)
- `mark_pending_payment()`
- `mark_paid()` after successful Payment verification
- `request_cancellation()`
- `can_be_cancelled()` according to the final policy

**Rules**
- Each checkout creates a new Order.
- Item price/name snapshots must be retained independently of the current Catalog.
- An unpaid Order is not visible to the Kitchen.

## 2. `OrderItem`

**Proposed fields**
- `id: UUID`
- `order_id: FK(Order)`
- `food_id: FK(Food)` for historical/analytical reference if the record is retained
- `food_name_snapshot: string`
- `unit_price_snapshot: Decimal`
- `quantity: positive integer`
- `line_total: Decimal`
- `preparation_status: OrderItemStatus`
- `special_instructions: text | null`
- `created_at`, `updated_at`

**Behaviors**
- `calculate_line_total()`
- `change_preparation_status(new_status)` with transition validation
- `mark_ready()` if the transition is valid

Two configurations of the same Food must be separate OrderItems. The backend must not automatically merge them unless the full configuration is identical and an explicit merge policy has been defined.

## 3. `OrderItemAddOn`

**Proposed fields**
- `id: UUID`
- `order_item_id: FK(OrderItem)`
- `food_addon_id: FK(FoodAddOn)` for traceability, if the record is retained
- `addon_name_snapshot: string`
- `unit_price_snapshot: Decimal`
- `quantity: positive integer`
- `line_total: Decimal`

**Rules**
- Store a quantity for each selected add-on.
- Snapshot the price at order time.
- Add-ons are optional; an OrderItem without any OrderItemAddOn records is valid.

## 4. `CancellationRequest`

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

The time/status conditions that make an order eligible for cancellation must be finalized before the MVP cancellation policy is implemented.

## 5. Status History

### `OrderStatusHistory`
- `id`, `order_id`, `old_status`, `new_status`, `changed_by`, `reason`, `created_at`.

### `OrderItemStatusHistory`
- `id`, `order_item_id`, `old_status`, `new_status`, `changed_by`, `created_at`.

History is retained for traceability and troubleshooting; the current status remains accessible on the primary record.

## 6. Initial Proposed Statuses

### Order

- `PENDING_PAYMENT`
- `PAID` or `CONFIRMED` (one final name must be selected)
- `IN_PREPARATION` (if an aggregate status of items is required)
- `READY` (all required items are ready)
- `COMPLETED`
- `CANCELLATION_REQUESTED`
- `CANCELLED`
- `PAYMENT_FAILED` / `EXPIRED` (policy details TBD)

This list is not yet a final contract. Important recommendation: keep payment status in Payment as far as possible, and separate preparation and cancellation concerns so that one Enum does not carry too many responsibilities.

### OrderItem

- `PENDING` or `QUEUED`
- `PREPARING`
- `READY`
- `COMPLETED` (if per-item completion is needed)
- `CANCELLED` (if item cancellation is approved)

Allowed transitions and final status names must be approved in a State Transition Table.

## 7. Initial Class Diagram

```mermaid
classDiagram
    class Order {
      UUID id
      UUID customer_id
      UUID table_id
      string order_number
      OrderStatus status
      Decimal subtotal
      Decimal total
      datetime paid_at
      calculate_totals()
      mark_paid()
      request_cancellation()
    }
    class OrderItem {
      UUID id
      UUID order_id
      UUID food_id
      string food_name_snapshot
      Decimal unit_price_snapshot
      int quantity
      Decimal line_total
      OrderItemStatus preparation_status
      change_preparation_status()
    }
    class OrderItemAddOn {
      UUID id
      UUID order_item_id
      string addon_name_snapshot
      Decimal unit_price_snapshot
      int quantity
      Decimal line_total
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

## 8. Checkout Transaction

Checkout should perform validation and Order creation within a database transaction where practical. A network call to the gateway must not be held open inside a long-running database transaction. The exact sequence for creating the Order and PaymentAttempt, and recovery behavior after a timeout, must be specified in the Payments/Checkout implementation.
