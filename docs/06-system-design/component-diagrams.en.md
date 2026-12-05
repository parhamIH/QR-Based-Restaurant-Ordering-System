# Component Diagrams

## 1. System Component Overview

The following diagram illustrates the main system components and the relationships between the Frontend, Backend modules, database, and infrastructure services.

```mermaid
flowchart TB
    subgraph Client["Frontend - React"]
        MENU["Public Menu"]
        CART["Cart & Checkout"]
        AUTH["Customer Authentication"]
        TRACK["Order Tracking"]
        KITCHEN["Kitchen UI"]
        ADMIN["Management UI"]
        API_CLIENT["API Client / Query State"]
    end

    subgraph Backend["Backend - Django + DRF"]
        ROUTER["API Layer"]
        APP["Application Workflows"]

        subgraph Modules["Domain Modules"]
            CUSTOMER_AUTH["Customer Auth"]
            IDENTITY["Identity"]
            STAFF["Staff Access"]
            CATALOG["Catalog"]
            TABLES["Tables"]
            SETTINGS["Restaurant Settings"]
            ORDERS["Orders"]
            PAYMENTS["Payments"]
            NOTIFY["Notifications"]
        end
    end

    DB[("PostgreSQL")]
    REDIS[("Redis - Temporary State")]
    PG["Payment Gateway"]
    SMS["SMS Gateway"]

    MENU --> API_CLIENT
    CART --> API_CLIENT
    AUTH --> API_CLIENT
    TRACK --> API_CLIENT
    KITCHEN --> API_CLIENT
    ADMIN --> API_CLIENT

    API_CLIENT --> ROUTER
    ROUTER --> APP

    APP --> CUSTOMER_AUTH
    APP --> STAFF
    APP --> CATALOG
    APP --> TABLES
    APP --> SETTINGS
    APP --> ORDERS
    APP --> PAYMENTS
    APP --> NOTIFY

    CUSTOMER_AUTH --> IDENTITY
    CUSTOMER_AUTH --> REDIS
    CUSTOMER_AUTH --> NOTIFY

    STAFF --> IDENTITY
    STAFF --> DB

    IDENTITY --> DB
    CATALOG --> DB
    TABLES --> DB
    SETTINGS --> DB
    ORDERS --> DB
    PAYMENTS --> DB
    NOTIFY --> DB

    PAYMENTS <--> PG
    NOTIFY <--> SMS
```

### Component Interaction Notes

- `API Layer` receives Frontend requests and routes them to the appropriate workflow.
- `Application Workflows` coordinate interactions between business modules.
- `Identity` owns the shared `User` model and persistent user identity information.
- `Customer Auth` manages the OTP authentication workflow and uses Identity to create or retrieve users.
- `Redis` stores temporary OTP state and rate-limiting data.
- `Notifications` submits SMS messages to the SMS Gateway and records delivery outcomes.
- `Staff Access` controls staff permissions using the shared User model and Django Groups and Permissions.
- Modules with persistent data store information owned by their respective domains in PostgreSQL.

**Note:** Redis is an infrastructure service, not a Django Domain Module. The Frontend does not communicate directly with Redis; all Redis operations are handled by the Backend.

## 2. Customer OTP Authentication Sequence

This diagram illustrates the two main stages of customer authentication: requesting an OTP and verifying it.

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
    participant Identity
    participant DB as PostgreSQL

    Customer->>UI: Enter phone number
    UI->>API: Request OTP
    API->>CA: request_otp(phone, IP)

    CA->>Redis: Check rate limits and resend cooldown
    Redis-->>CA: Request allowed

    CA->>CA: Generate 6-digit OTP
    CA->>CA: Calculate HMAC digest

    CA->>Redis: Store digest and challenge state
    Note over CA,Redis: TTL = 120 seconds<br/>Resend cooldown = 60 seconds

    CA->>Notify: Request SMS delivery
    Notify->>SMS: Submit OTP message
    SMS-->>Notify: Provider delivery result
    Notify-->>CA: Delivery outcome

    CA-->>API: OTP request result
    API-->>UI: Request response

    Customer->>UI: Enter OTP
    UI->>API: Verify OTP
    API->>CA: verify_otp(phone, code)

    CA->>Redis: Atomically verify and consume challenge

    alt Invalid, expired, or attempts exceeded
        Redis-->>CA: Verification rejected
        CA-->>API: Verification failure
        API-->>UI: Error response
    else Verification successful
        Redis-->>CA: Valid challenge consumed
        CA->>Identity: Get or create User
        Identity->>DB: Retrieve or create User
        Identity->>DB: Update phone_verified_at
        DB-->>Identity: Persisted User
        Identity-->>CA: Verified User
        CA-->>API: Verification successful
        API-->>UI: Authentication success
    end
```

### OTP Process Rules

- The OTP contains 6 digits.
- The challenge validity period is 120 seconds.
- Resending is not allowed within the 60-second cooldown.
- Each challenge allows a maximum of five failed attempts.
- The raw OTP is not stored in Redis; an HMAC-based digest is stored instead.
- Verification and consumption must be atomic to prevent the same code from being used more than once.
- After successful verification, Customer Auth uses Identity to create or retrieve the User.
- The phone verification timestamp is persisted in PostgreSQL.
- Notifications is responsible only for message delivery and provider outcomes; it does not validate OTP codes.
- Temporary challenge state is not stored in PostgreSQL.
- The final authentication token issuance and storage strategy requires a separate architectural decision.

## 3. Order Checkout and Payment Sequence

This diagram illustrates the main Checkout flow. Creating an order does not automatically make it eligible for kitchen processing. The order becomes eligible only after a trusted successful payment result has been confirmed.

```mermaid
sequenceDiagram
    autonumber
    participant UI as React
    participant API as Django API
    participant SET as Restaurant Settings / Tables
    participant CAT as Catalog
    participant ORD as Orders
    participant PAY as Payments
    participant PG as Payment Gateway

    UI->>API: POST /orders/checkout

    API->>SET: Validate table and business hours
    SET-->>API: Validation result

    API->>CAT: Validate foods, add-ons and current prices
    CAT-->>API: Validated menu data

    API->>ORD: Create Order and price snapshots
    ORD-->>API: Order created

    API->>PAY: Create Payment / PaymentAttempt
    PAY->>PG: Initiate payment
    PG-->>PAY: Payment initiation data

    PAY-->>API: Payment initiation result
    API-->>UI: Order and payment redirect data

    UI->>PG: Customer completes payment
    PG-->>API: Payment callback / webhook

    API->>PAY: Verify payment result
    PAY->>PAY: Apply result idempotently

    alt Payment successful
        PAY->>ORD: Confirm payment eligibility
        ORD->>ORD: Mark order eligible for kitchen processing
    else Payment failed
        PAY->>ORD: Keep order out of kitchen processing
    end
```

## 4. Boundary Notes

- The Frontend communicates with the Backend only through its API.
- Customer Auth owns the customer authentication workflow.
- Identity owns the shared User model.
- Redis is used only for temporary OTP state and rate limiting.
- Notifications handles message delivery, not authentication logic.
- Staff Access uses the shared User model and Django permissions.
- Orders owns the preparation status of each order item.
- Payments owns transactions and refunds.
- An order must not enter kitchen preparation before successful payment confirmation.
- PostgreSQL is the system's persistent database; Redis does not replace it.
- Each module owns its domain data, even when the physical database is shared.