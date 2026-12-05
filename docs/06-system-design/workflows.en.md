# System Workflows

## 1. QR to Menu Display

```mermaid
sequenceDiagram
    actor Customer
    participant Browser
    participant API
    participant Tables
    participant Catalog

    Customer->>Browser: Scan table QR
    Browser->>API: Resolve QR token
    API->>Tables: Find table by token
    Tables-->>API: Table + active state
    API->>Catalog: Get public active menu
    Catalog-->>API: Categories and foods
    API-->>Browser: Menu + table context
    Browser-->>Customer: Render menu
```

If the QR token is invalid, an understandable error page is displayed. If the table is inactive, the UI receives that state; the menu may still be viewed, but a new order is not permitted.

## 2. OTP Request and Verification

This workflow consists of two main stages: requesting an OTP and verifying the submitted code.

### 2.1. OTP Request

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Notify as Notifications
    participant SMS as SMS Gateway

    Customer->>UI: Enter phone number
    UI->>API: Request OTP
    API->>CA: request_otp(phone, client_ip)

    CA->>Redis: Check phone/IP rate limits and resend cooldown

    alt Rate limit or cooldown exceeded
        Redis-->>CA: Request rejected
        CA-->>API: Rate limit response
        API-->>UI: Request rejected
    else Request allowed
        Redis-->>CA: Request allowed
        CA->>CA: Generate 6-digit OTP using CSPRNG
        CA->>CA: Calculate HMAC-SHA256 digest
        CA->>Redis: Store digest and challenge state
        Note over CA,Redis: Challenge TTL = 120 seconds<br/>Resend cooldown = 60 seconds
        CA->>Notify: Request SMS delivery
        Notify->>SMS: Submit OTP message
        SMS-->>Notify: Provider response
        Notify-->>CA: Delivery submission result
        CA-->>API: OTP request result
        API-->>UI: Request response
    end
```

### 2.2. OTP Verification

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Identity
    participant DB as PostgreSQL

    Customer->>UI: Enter received OTP
    UI->>API: Submit OTP for verification
    API->>CA: verify_otp(phone, code)

    CA->>Redis: Retrieve challenge state
    CA->>Redis: Verify and consume challenge atomically

    alt Invalid OTP and attempts remain
        Redis-->>CA: Reject and increment failed attempts
        CA-->>API: Verification failure
        API-->>UI: Invalid code response
    else Expired or attempts exceeded
        Redis-->>CA: Challenge expired or blocked
        CA-->>API: Verification failure
        API-->>UI: Expired or blocked response
    else Valid OTP
        Redis-->>CA: Challenge verified and consumed
        CA->>Identity: Get or create User
        Identity->>DB: Retrieve or create User
        Identity->>DB: Update phone_verified_at
        DB-->>Identity: Persisted User
        Identity-->>CA: Verified User
        CA-->>API: Verification successful
        API-->>UI: Authentication success response
    end
```

### Finalized MVP OTP Policy

| Property | Value |
|---|---|
| Code length | 6 digits |
| Challenge validity | 120 seconds |
| Resend cooldown | 60 seconds |
| Maximum failed attempts per challenge | 5 |
| Delivery method | SMS |
| Reusability | No; each code is single-use |

### Operational and Security Rules

- OTP generation must use a cryptographically secure random-number generator (CSPRNG).
- The raw OTP is not stored in Redis; an HMAC-SHA256-based digest is stored instead.
- The HMAC secret must be separate from Redis and must not be committed to Git.
- Redis key identifiers must be derived from phone numbers using HMAC; raw phone numbers must not appear in Redis key names.
- Rate limiting is applied by phone number and IP address.
- Attempt counting and single-use challenge consumption must be atomic, preventing concurrent requests from reusing the same code.
- Notifications is responsible only for message delivery and provider outcomes; it must not implement OTP validation logic.
- Raw OTP values must not be stored in logs or general message-delivery records.
- Temporary challenge state is stored in Redis; no corresponding PostgreSQL ORM model is introduced.
- After successful verification, Customer Auth uses Identity to create or retrieve the User.
- The phone verification timestamp is persisted in the `phone_verified_at` field in PostgreSQL.
- If Redis is unavailable, the OTP workflow must fail with a controlled error; PostgreSQL must not be used as a fallback.
- The final token type, issuance, storage, and revocation strategy remains open and requires a separate architectural decision.

## 3. Checkout and Payment

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Checkout as Checkout Workflow
    participant Settings
    participant Catalog
    participant Orders
    participant Payments
    participant Gateway

    Customer->>UI: Confirm cart
    UI->>Checkout: Submit items + table context
    Checkout->>Settings: Check hours and orders_enabled
    Checkout->>Catalog: Revalidate food/add-on availability and prices
    Checkout->>Checkout: Recalculate total on server
    Checkout->>Orders: Create independent pending Order with snapshots
    Checkout->>Payments: Create Payment and PaymentAttempt
    Payments->>Gateway: Initiate payment
    Gateway-->>UI: Redirect/Payment URL (provider flow)
    Gateway-->>Payments: Callback/Webhook
    Payments->>Gateway: Verify transaction
    Payments->>Payments: Apply result once (idempotent)
    Payments->>Orders: Payment SUCCESS; move Order to QUEUED
```

**Invariant:** The order must not appear in the Kitchen Queue until a trusted payment result has been verified and recorded by the Backend.

## 4. Preparation and Customer Tracking

```mermaid
sequenceDiagram
    actor KitchenStaff
    participant KitchenUI
    participant API
    participant Orders
    actor Customer
    participant CustomerUI

    KitchenStaff->>KitchenUI: Open kitchen queue
    KitchenUI->>API: GET paid kitchen orders
    API->>Orders: Query kitchen-eligible orders
    Orders-->>API: Paid orders and items
    API-->>KitchenUI: Queue
    KitchenStaff->>KitchenUI: Change one item status
    KitchenUI->>API: PATCH order-item status
    API->>Orders: Validate transition and persist history
    Orders-->>API: Updated item
    CustomerUI->>API: Poll order status
    API-->>CustomerUI: Current item statuses
    CustomerUI-->>Customer: Show updated status
```

`READY` means ready for collection. `COMPLETED` means actual handover; the person responsible for recording it has not yet been determined.

## 5. Cancellation and Refund

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Orders
    actor Staff
    participant Payments
    participant Gateway

    Customer->>UI: Request cancellation
    UI->>Orders: Create CancellationRequest
    Orders-->>Staff: Pending request visible
    Staff->>Orders: Approve or reject

    alt Approved and payment exists
        Orders->>Payments: Start refund process
        Payments->>Gateway: Refund request
        Gateway-->>Payments: Refund result/reference
        Payments->>Payments: Update refund status
    else Rejected
        Orders->>Orders: Mark request rejected
    end
```

Cancellation approval and Refund success are separate events. Refund statuses such as `Pending`, `Accepted`, `Failed`, and `Unknown` must be finalized according to the selected gateway.

## 6. Order-Acceptance Constraint

Both conditions must be true during checkout:

1. `orders_enabled = true`
2. The current time in the restaurant's configured time zone is within the business-hours window.

Otherwise, a new order is rejected, while the public menu API and customer order history remain available.