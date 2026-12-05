# Module Decomposition

## Decomposition Principles

- Each module has a clear and explainable business responsibility.
- Each module owns the models and data rules of its domain.
- A module may use another module's capabilities without owning its data.
- Application workflows may coordinate multiple modules without owning their data.
- UI areas do not necessarily correspond to domain modules.
- Infrastructure services such as PostgreSQL and Redis are not domain modules by themselves.

## 1. Identity

**Responsibility:** Manage the identity and core user information shared across the system.

**Primary model:** `User`

The user model in this module is implemented by extending Django's `AbstractUser`.

**Responsibilities:**

- Store the user's phone number as the login identifier.
- Enforce phone-number uniqueness.
- Validate phone numbers according to the E.164 format.
- Store the phone verification timestamp in `phone_verified_at`.
- Provide user creation and retrieval capabilities for authentication modules.

**Data ownership:** Identity owns the shared `User` model and stores persistent user identity information in PostgreSQL.

**Boundary:** This module does not manage the OTP lifecycle, send SMS messages, or determine OTP validity. Those responsibilities belong to Customer Auth and Notifications.

## 2. Customer Auth

**Responsibility:** Manage customer authentication through phone numbers and one-time passwords (OTP).

**Dedicated persistent models:** The current design does not introduce separate `Customer` or `OTPChallenge` models in PostgreSQL.

**Behaviors:**

- Receive OTP request submissions.
- Generate OTP values using a cryptographically secure random-number generator.
- Enforce request limits by phone number and IP address.
- Enforce the OTP resend cooldown.
- Request SMS delivery through Notifications.
- Validate OTP values, expiration, and failed-attempt limits.
- Consume each OTP after successful verification.
- Create or retrieve the user through Identity.
- Update the phone verification timestamp in Identity.
- Prepare the authentication flow for issuing credentials after successful verification.

**MVP OTP Policy:**

- Code length: 6 digits.
- Validity period: 120 seconds.
- Resend cooldown: 60 seconds.
- Maximum failed attempts per challenge: 5.
- Delivery method: SMS.
- Each code is single-use.

**Boundary:** Customer Auth owns the authentication logic and OTP validation rules, but it does not persist temporary challenge state in PostgreSQL. That state is stored in Redis.

The final strategy for issuing and storing authentication tokens requires a separate architectural decision.

## 3. Staff Access

**Responsibility:** Manage staff access to administrative and operational capabilities.

**Identity foundation:** Uses the shared `identity.User` model.

**Proposed access mechanism:** Django Groups and Permissions.

**Behaviors:**

- Check permissions for administrative areas.
- Control access to restaurant-management operations.
- Separate access levels for roles such as Manager and Kitchen Staff.
- Enforce permissions on the backend.

**Boundary:** The current design does not introduce a separate `StaffUser` model. Staff members also use the shared User model, while their access levels are managed through Groups and Permissions.

The final staff authentication method has not yet been decided and remains separate from customer OTP authentication.

## 4. Catalog

**Responsibility:** Manage current menu data and food products.

**Proposed models:**

- `Category`
- `Food`
- `AddOn`
- `FoodAddOn`

**Behaviors:**

- Manage categories and foods.
- Manage current food prices.
- Activate or deactivate foods and mark them unavailable.
- Define permitted add-ons for each food.
- Manage add-on information.

**Boundary:** Catalog owns current food and price information. Orders owns the purchase-time price and order snapshots.

## 5. Tables

**Responsibility:** Manage physical restaurant tables and their QR identifiers.

**Proposed model:** `RestaurantTable`

**Behaviors:**

- Create and manage tables.
- Generate and resolve QR identifiers or tokens.
- Activate or deactivate tables.
- Identify a table when a customer enters the system through its QR code.

**Constraint:** Table information associated with historical orders must be retained.

## 6. Restaurant Settings

**Responsibility:** Manage general restaurant settings and conditions for accepting new orders.

**Proposed model:** `RestaurantSettings` (one logical record in the MVP)

**Behaviors:**

- `update_business_hours`
- `enable_orders`
- `disable_orders`
- `is_within_business_hours`
- `can_accept_new_order`

**Boundary:** This module owns business-hour settings and the ability to accept new orders. Other modules use its rules to determine whether a new order may be placed.

## 7. Orders

**Responsibility:** Manage orders, items, purchase-time snapshots, and the order status lifecycle.

**Proposed models:**

- `Order`
- `OrderItem`
- `OrderItemAddOn`
- `CancellationRequest`
- `OrderStatusHistory`
- `OrderItemStatusHistory`

**Behaviors:**

- Create independent orders.
- Record order items and selected add-ons.
- Calculate and retain purchase-time price snapshots.
- Validate order-item status transitions.
- Manage order cancellation requests.
- Record order and item status history.

**Boundary:**

- Catalog owns current food prices.
- Orders owns the purchase-time price and information snapshots.
- Food preparation and individual item statuses are also owned by Orders.
- An order becomes eligible for kitchen processing only after a trusted successful payment result has been received.

## 8. Payments

**Responsibility:** Manage financial transactions, payment attempts, and refunds.

**Proposed models:**

- `Payment`
- `PaymentAttempt`
- `Refund`

**Behaviors:**

- Create payment requests.
- Record payment attempts.
- Integrate with payment gateways through an Adapter.
- Verify and confirm payment results.
- Handle idempotency to prevent duplicate payment-result processing.
- Manage refunds.

**Boundary:**

- Payments owns transaction information and financial outcomes.
- Orders determines the order's processing eligibility based on a trusted payment result.
- Provider-specific integration logic should not be implemented directly inside Orders.

## 9. Notifications

**Responsibility:** Manage message delivery and record delivery-attempt outcomes through communication providers.

**Proposed models:**

- `Notification`
- `NotificationAttempt`
- `NotificationTemplate`

**Behaviors:**

- Send SMS messages through an SMS Provider.
- Record delivery results and provider responses.
- Perform controlled retries when permitted.
- Provide a shared interface for other modules to use messaging services.

**Boundary:**

- Notifications is responsible for message delivery, not OTP generation or validation.
- Customer Auth determines which code is valid and when a message should be sent.
- Notifications must not implement authentication logic.
- Raw OTP values must not be stored in logs or general message-delivery records.

## Infrastructure and Elements Outside the Domain-Module List

### Redis

Redis is a shared infrastructure service, not a domain module.

In the MVP, it is used for:

- Temporary OTP challenge state.
- HMAC-based OTP digests.
- Failed-attempt counters.
- TTL and automatic challenge expiration.
- Resend cooldown enforcement.
- Rate limiting by phone number and IP address.

Temporary OTP data is stored in Redis; no corresponding PostgreSQL ORM model is introduced.

### Cart

In the MVP, the cart is primarily managed as frontend state and does not necessarily require an independent backend domain module.

### Checkout Workflow

An Application Layer workflow that coordinates the order-submission process.

It may interact with Customer Auth, Identity, Catalog, Tables, Restaurant Settings, Orders, and Payments, but it does not own their data.

### Kitchen

Kitchen is an application view for kitchen staff to access orders and manage item statuses through Orders.

### Manager

Manager is an access role and does not necessarily require an independent domain module or model.

## Data Ownership

| Data or responsibility | Owner |
|---|---|
| Shared user identity and User model | Identity |
| Phone verification timestamp | Identity |
| OTP request and validation logic | Customer Auth |
| Temporary OTP state and rate limits | Redis / Infrastructure |
| SMS delivery and delivery outcomes | Notifications |
| Staff access and permissions | Staff Access / Django Permissions |
| Current food prices and availability | Catalog |
| QR identifiers and table status | Tables |
| Business hours and `orders_enabled` | Restaurant Settings |
| Purchase snapshots, OrderItems, and preparation statuses | Orders |
| Payment, PaymentAttempt, and Refund | Payments |

## Module Dependencies and Interactions

- Customer Auth uses Identity to create or retrieve users.
- Customer Auth uses Redis for temporary OTP state and rate limiting.
- Customer Auth uses Notifications to request SMS delivery.
- Notifications uses the SMS Provider to deliver messages and does not participate in OTP validation.
- Staff Access uses the shared Identity model and Django Groups and Permissions.
- Checkout Workflow coordinates multiple modules without owning their data.
- Payments manages financial outcomes, while Orders determines order-processing eligibility based on a trusted payment result.