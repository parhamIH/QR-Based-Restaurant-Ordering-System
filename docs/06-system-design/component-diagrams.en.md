# Component Diagrams

## 1. System Component View

```mermaid
flowchart TB
    subgraph Client[Frontend - React]
      MENU[Public Menu]
      CART[Cart & Checkout]
      AUTH[Customer Authentication]
      TRACK[Order Tracking]
      KITCHEN[Kitchen UI]
      ADMIN[Management UI]
      API_CLIENT[API Client / Query State]
    end
    subgraph Backend[Backend - Django + DRF]
      ROUTER[API Layer]
      APP[Application Workflows]
      ACCESS[Access Modules]
      CATALOG[Catalog Module]
      TABLES[Tables Module]
      SETTINGS[Restaurant Settings]
      ORDERS[Orders Module]
      PAYMENTS[Payments Module]
      NOTIFY[Notifications Module]
    end
    DB[(PostgreSQL)]
    PG[Payment Gateway]
    SMS[SMS Gateway]
    MENU --> API_CLIENT
    CART --> API_CLIENT
    AUTH --> API_CLIENT
    TRACK --> API_CLIENT
    KITCHEN --> API_CLIENT
    ADMIN --> API_CLIENT
    API_CLIENT --> ROUTER --> APP
    APP --> ACCESS
    APP --> CATALOG
    APP --> TABLES
    APP --> SETTINGS
    APP --> ORDERS
    APP --> PAYMENTS
    APP --> NOTIFY
    ACCESS --> DB
    CATALOG --> DB
    TABLES --> DB
    SETTINGS --> DB
    ORDERS --> DB
    PAYMENTS --> DB
    NOTIFY --> DB
    PAYMENTS <--> PG
    NOTIFY <--> SMS
```

## 2. Checkout Sequence

```mermaid
sequenceDiagram
    participant UI as React
    participant API as Django API
    participant CAT as Catalog
    participant SET as Settings/Tables
    participant ORD as Orders
    participant PAY as Payments
    participant PG as Payment Gateway
    UI->>API: POST /orders/checkout
    API->>SET: Validate table and order window
    API->>CAT: Validate foods, add-ons and current prices
    API->>ORD: Create independent Order + snapshots
    API->>PAY: Create Payment/Attempt
    PAY-->>API: Payment initiation data
    API-->>UI: Order + payment redirect data
    UI->>PG: Customer completes payment
    PG-->>API: Callback/Webhook
    API->>PAY: Verify result and apply idempotently
    PAY->>ORD: Mark order eligible for kitchen
```

## 3. Boundary Notes

- Each role's UI uses APIs from the same backend; Kitchen does not require a separate frontend or backend project.
- Orders owns item preparation status.
- Payments owns transactions and Refunds.
- Notifications handles only message submission and provider results.
- The database is shared, but table ownership follows module boundaries.
