# Domain Model

## 1. Main Concepts

The domain is divided into eight areas: staff identity, customer identity, Catalog, tables, restaurant settings, orders, payments, and notifications.

## 2. Entities

| Module | Entities | Responsibility |
|---|---|---|
| Staff Access | StaffUser, Role, Permission | Staff identity and permissions |
| Customer Access | Customer, OTPChallenge | Customer account and mobile-number verification |
| Catalog | Category, Food, AddOn, FoodAddOn | Current menu |
| Tables | RestaurantTable | Tables and QR codes |
| Restaurant Settings | RestaurantSettings | Business hours and order-acceptance status |
| Orders | Order, OrderItem, OrderItemAddOn, CancellationRequest, OrderStatusHistory, OrderItemStatusHistory | Orders, items, snapshots, status, and cancellation |
| Payments | Payment, PaymentAttempt, Refund | Payment and refund |
| Notifications | Notification, NotificationAttempt, NotificationTemplate | Message submission and provider result |

## 3. Main Relationships

- A Category has one-to-many Food records.
- Food and AddOn have a many-to-many relationship through FoodAddOn.
- A RestaurantTable can be associated with multiple Orders over time.
- A Customer can place multiple Orders.
- An Order contains one or more OrderItems.
- Each OrderItem references one Food and may contain multiple OrderItemAddOn records.
- Each Order has one payment flow in the current proposal: one Payment per Order, with multiple PaymentAttempts per Payment.
- A Payment may have associated Refund records; the number and policy for multiple refunds are TBD.
- An Order may have multiple CancellationRequest and OrderStatusHistory records.
- An OrderItem may have multiple OrderItemStatusHistory records.
- StaffUser and Role are many-to-many; Role and Permission are also many-to-many.
- A Notification has multiple NotificationAttempt records.

## 4. Important Design Principles

### Price Snapshots
Catalog stores current prices. During checkout, the names/prices of the selected Food and AddOns are copied into OrderItem and OrderItemAddOn. A historical invoice must not change when menu prices are updated.

### Difference Between Food and OrderItem
Food is the current menu definition; OrderItem is a purchased instance in a specific order. Multiple OrderItems may refer to the same Food but have different configurations.

### Add-ons
FoodAddOn defines whether an AddOn is allowed for a Food and its price for that association. OrderItemAddOn stores the customer's actual selection, quantity, and price snapshot.

### Item Status
Preparation status is stored on OrderItem, not only on Order. Order may have payment/cancellation/aggregate status, but it must not erase item-level detail.

### Separation of Cancellation and Refund
CancellationRequest represents the business decision to cancel; Refund represents the financial outcome. An `APPROVED` cancellation does not necessarily mean a successful refund.

## 5. Proposed Data Types

- Entity identifiers: UUID is proposed.
- Amounts: Decimal with appropriate precision, not Float.
- Event timestamps: timezone-aware DateTime.
- Mobile numbers: store a canonical/normalized value in a dedicated field; the final format depends on the target country/provider.
- Snapshot prices and currency: the currency and monetary unit must be specified in project settings; the final unit has not yet been recorded.

## 6. Items to Finalize Before Migrations

- Complete status sets for Order, Payment, Refund, and OrderItem.
- Final Payment-to-Order cardinality and multiple-PaymentAttempt policy.
- Behavior when Customer or Food is changed/deleted (hard deletion of historical data is not preferred).
- Numeric/currency fields and amount-rounding rules.
- QR-token type and lifecycle.
