# Module Decomposition

## Decomposition Principles

- Each module has an understandable business responsibility.
- A module owns the models and data rules of its domain.
- Application workflows may coordinate multiple modules without owning their data.
- UI areas do not necessarily correspond to domain modules.

## 1. Staff Access

**Responsibility:** Staff identity and access control.

**Proposed models:** `StaffUser`, `Role`, `Permission`  
**Behaviors:** Sign in, sign out, and evaluate roles and permissions.  
**Note:** Manager and Kitchen Staff are roles/access profiles; they do not have to be separate modules. The staff authentication method is TBD.

## 2. Customer Access

**Responsibility:** Customer identity and OTP lifecycle.

**Models:** `Customer`, `OTPChallenge`  
**Behaviors:** Request OTP, verify OTP, create or retrieve a Customer, and issue authentication credentials.  
**Boundary:** Notifications sends the SMS; Customer Access decides which code is valid.

## 3. Catalog

**Responsibility:** Current menu data.

**Models:** `Category`, `Food`, `AddOn`, `FoodAddOn`  
**Behaviors:** Manage categories and foods, current prices, active/unavailable state, and permitted add-ons.

## 4. Tables

**Responsibility:** Physical tables and their QR identifiers.

**Model:** `RestaurantTable`  
**Behaviors:** Create tables, generate/resolve QR tokens, and activate/deactivate tables.  
**Constraint:** Historical orders associated with a table must be retained.

## 5. Restaurant Settings

**Responsibility:** Business hours and the ability to accept new orders.

**Model:** `RestaurantSettings` (one logical record in the MVP)  
**Behaviors:** `update_business_hours`, `enable_orders`, `disable_orders`, `is_within_business_hours`, `can_accept_new_order`.

## 6. Orders

**Responsibility:** Orders, items, snapshots, status lifecycle, and cancellation.

**Models:** `Order`, `OrderItem`, `OrderItemAddOn`, `CancellationRequest`, `OrderStatusHistory`, `OrderItemStatusHistory`.  
**Behaviors:** Create independent orders, calculate/store snapshots, validate item-status transitions, accept cancellation requests, and record history.  
**Boundary:** Catalog owns current prices; Orders retains prices at purchase time.

## 7. Payments

**Responsibility:** Payment transactions and refunds.

**Models:** `Payment`, `PaymentAttempt`, `Refund`.  
**Behaviors:** Create attempts, verify transactions, record results, handle idempotency, and process refunds.  
**Boundary:** Payments owns financial outcomes; Orders determines processing eligibility based on a trusted payment result.

## 8. Notifications

**Responsibility:** Submit messages and retain delivery-attempt outcomes.

**Models:** `Notification`, `NotificationAttempt`, `NotificationTemplate`.  
**Behaviors:** Send SMS, record provider results, and perform controlled retries.  
**Boundary:** Notifications does not generate or validate OTP values and must not store raw OTP values in logs.

## Elements Outside the Domain-Module List

- **Cart:** Primarily frontend state in the MVP.
- **Checkout Workflow:** Application-layer coordinator among Customer, Catalog, Tables, Settings, Orders, and Payments.
- **Kitchen:** A UI/application view for working with Orders.
- **Manager:** An access role.

## Data Ownership and Dependencies

| Data/rule | Owner |
|---|---|
| Customer identity/status and OTP | Customer Access |
| Current food price and active state | Catalog |
| QR token and table status | Tables |
| Business hours and `orders_enabled` | Restaurant Settings |
| Purchase snapshots, OrderItems, and preparation statuses | Orders |
| Payment, attempts, and refunds | Payments |
| Message-submission result | Notifications |
| Staff roles and permissions | Staff Access |
