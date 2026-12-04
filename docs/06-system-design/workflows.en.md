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

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant CustomerAccess
    participant Notifications
    participant SMS as SMS Gateway
    Customer->>UI: Enter mobile number
    UI->>CustomerAccess: Request OTP
    CustomerAccess->>CustomerAccess: Apply rate limit and create challenge
    CustomerAccess->>Notifications: Send OTP notification
    Notifications->>SMS: Submit SMS
    SMS-->>Notifications: Provider result
    Notifications-->>CustomerAccess: Delivery submission result
    Customer-->>UI: Enter received code
    UI->>CustomerAccess: Verify OTP
    CustomerAccess->>CustomerAccess: Validate expiry and attempts
    CustomerAccess->>CustomerAccess: Create or retrieve Customer
    CustomerAccess-->>UI: Authenticated customer result
```

Expiry time, code length, maximum attempts, and resend interval must be finalized as runtime parameters. Raw OTP values must not be stored in logs.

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

**Invariant:** The order must not appear in the Kitchen Queue until successful verification has been recorded by the backend.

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

Cancellation approval and Refund success are separate events. Refund statuses such as Pending/Accepted/Failed/Unknown must be finalized according to the selected gateway.

## 6. Order-Acceptance Constraint

Both conditions must be true during checkout:

1. `orders_enabled = true`
2. The current time in the restaurant's configured time zone is within the business-hours window.

Otherwise, a new order is rejected, while the public menu API and customer order history remain available.
