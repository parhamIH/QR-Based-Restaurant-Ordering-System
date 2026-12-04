# Diagram Catalog and Relationship Guide

**Project:** QR-Based Restaurant Ordering System  
**Document version:** `0.2.1`  
**Language:** English  
**Status:** Initial modeling baseline — review required before database migrations

## 1. Purpose

This document is the English-language guide to the diagrams included in the project documentation. It explains what each diagram represents, where it is stored, and how the main domain classes and database entities are related.

The diagrams are written as **Mermaid source blocks inside Markdown files**. They are editable text diagrams, not embedded PNG or JPEG images. Git can therefore track changes to the diagram source, and compatible Markdown viewers (including GitHub) can render them.

The current documentation archive contains **23 Mermaid diagram blocks**. These diagrams describe the proposed domain and workflows; they are not yet a final Django model implementation or production database schema.

## 2. Diagram Inventory

| Area | File | Diagram(s) | Purpose |
|---|---|---|---|
| Requirements | `docs/02-requirements/use-cases.en.md` | Actor/capability flowchart | Shows the main actors and the capabilities they use. This is a simplified use-case view, not a fully detailed UML use-case diagram. |
| Architecture | `docs/04-architecture/architecture-overview.en.md` | System context flowchart | Shows the React client, Django/DRF API, PostgreSQL, payment gateway, and SMS gateway. |
| Catalog | `docs/05-modeling/catalog-class-design.en.md` | Class diagram | Shows `Category`, `Food`, `AddOn`, and `FoodAddOn`, including their associations. |
| Domain model | `docs/05-modeling/class-diagrams.en.md` | Unified class diagram and module-responsibility flowchart | Provides a high-level view of the domain classes and the boundaries between modules. |
| Customer Access | `docs/05-modeling/customer-access-class-design.en.md` | Class diagram | Shows `Customer` and `OTPChallenge`. |
| Database model | `docs/05-modeling/erd.en.md` | Entity Relationship Diagram (ERD) | Shows the proposed relational entities, foreign-key associations, and important data constraints. |
| Notifications | `docs/05-modeling/notifications-class-design.en.md` | Class diagram | Shows notification templates, notifications, and provider attempts. |
| Orders | `docs/05-modeling/orders-class-design.en.md` | Class diagram | Shows orders, order items, selected add-ons, cancellation requests, and their relationships. |
| Payments | `docs/05-modeling/payments-class-design.en.md` | Class diagram | Shows payments, payment attempts, and refunds. |
| Staff Access | `docs/05-modeling/staff-access-class-design.en.md` | Class diagram | Shows staff users, roles, and permissions. |
| Status lifecycle | `docs/05-modeling/status-lifecycle.en.md` | Four state diagrams | Describes the proposed transitions for payments, order-item preparation, cancellation requests, and refunds. Notification lifecycle is described in text in the same file. |
| Tables and settings | `docs/05-modeling/tables-settings-class-design.en.md` | Class diagram | Shows restaurant tables, QR tokens, restaurant settings, and the settings updater association. |
| System components | `docs/06-system-design/component-diagrams.en.md` | Component flowchart and checkout sequence diagram | Shows frontend/backend components and the interaction sequence during checkout and payment. |
| System workflows | `docs/06-system-design/workflows.en.md` | Five sequence diagrams | Shows QR-to-menu, OTP authentication, checkout/payment, kitchen preparation/status tracking, and cancellation/refund workflows. |

### Diagram count by type

| Diagram type | Count |
|---|---:|
| Class diagrams | 8 |
| ERD | 1 |
| Flowcharts (including architecture, module responsibilities, and actor/capability view) | 4 |
| State diagrams | 4 |
| Sequence diagrams | 6 |
| **Total** | **23** |

## 3. Main Domain Relationships

The following relationships are represented across the unified class diagram, module-level class diagrams, and ERD. Cardinalities are conceptual and must be confirmed before creating the final database migrations.

### 3.1 Customer Access

- One `Customer` may have many `OTPChallenge` records over time (`1` to `0..*`).
- A customer's normalized phone number is unique.
- One `Customer` may place many `Order` records (`1` to `0..*`).
- `VerifiedPhoneClaim` is a conceptual verification result; it does not necessarily require its own database table.

### 3.2 Catalog

- One `Category` may contain many `Food` records (`1` to `0..*`).
- `Food` and `AddOn` have a many-to-many relationship implemented through `FoodAddOn`.
- `FoodAddOn` stores the add-on price and availability for a particular food. The pair (`food_id`, `addon_id`) should be unique.
- All add-ons are optional in the MVP. More than one unit of the same add-on may be selected; a maximum quantity has not been specified.

### 3.3 Tables and Restaurant Settings

- One `RestaurantTable` may be associated with many `Order` records over time (`1` to `0..*`).
- Each table has a unique, non-guessable QR token. Deactivating a table prevents new checkouts but does not erase historical orders.
- `RestaurantSettings` represents the single logical settings record in the MVP. A `StaffUser` may be recorded as the user who last updated the settings.

### 3.4 Orders

- One `Order` contains one or more `OrderItem` records (`1` to `1..*`).
- Each `OrderItem` references one `Food`; the same food can appear in multiple order items.
- Two configurations of the same food must remain separate `OrderItem` records when their selected add-ons or configuration differ.
- One `OrderItem` may have zero or many `OrderItemAddOn` records (`1` to `0..*`).
- `OrderItemAddOn` stores the selected add-on quantity and price/name snapshots. It may reference the corresponding `FoodAddOn` as its source for traceability.
- One `Order` may have many `CancellationRequest` records and many `OrderStatusHistory` records.
- One `OrderItem` may have many `OrderItemStatusHistory` records.
- Food and add-on names/prices are snapshotted at checkout so historical invoices do not change when the current catalog is edited.

### 3.5 Payments and Refunds

- The current proposal is one logical `Payment` per `Order` (`Order` to `0..1 Payment`). This is a design proposal and must be confirmed against the selected gateway and retry policy.
- One `Payment` may have multiple `PaymentAttempt` records (`1` to `0..*` in the ERD; at least one attempt is expected once payment initiation starts).
- One `Payment` may have zero or many `Refund` records (`1` to `0..*`). Support for partial or multiple refunds remains undecided.
- A successful payment is recorded only after backend verification. A duplicate provider callback must not create a second financial state transition; idempotency is required.
- Approval of a `CancellationRequest` and successful completion of a `Refund` are separate events.

### 3.6 Staff Access

- `StaffUser` and `Role` have a many-to-many relationship.
- `Role` and `Permission` have a many-to-many relationship.
- A staff user may be recorded as the actor who changed an order or order-item status.
- The current operational roles are `KITCHEN_STAFF` and `MANAGER`. A manager is a role, not a separate domain module.

### 3.7 Notifications

- One `NotificationTemplate` may be used to render many `Notification` records (`1` to `0..*`).
- One `Notification` may have many `NotificationAttempt` records (`1` to `0..*`).
- `Customer Access` owns OTP creation and validation. `Notifications` owns message submission and provider-result tracking.
- Provider acceptance is not necessarily the same as confirmed message delivery. The model distinguishes `ACCEPTED`, `DELIVERED`, `FAILED`, and `UNKNOWN` outcomes.

## 4. Important Workflow Relationships

The sequence diagrams describe interactions among actors, the frontend, application workflows, domain modules, and external services.

1. **QR to menu:** The QR token is resolved by the Tables module; the Catalog module returns the public active menu.
2. **OTP authentication:** Customer Access creates and validates the OTP challenge; Notifications submits the SMS through the SMS gateway. A customer account is created or retrieved after successful verification.
3. **Checkout and payment:** The backend checks restaurant settings and table eligibility, revalidates catalog items and prices, creates an independent order with price snapshots, and initiates payment. The order becomes visible to the kitchen only after the backend verifies payment success.
4. **Kitchen preparation:** Kitchen staff update the status of each order item. The customer-facing page obtains updated status through REST polling in the MVP.
5. **Cancellation and refund:** A staff member reviews the cancellation request. If approved and a successful payment exists, the Payments module starts a separate refund process.

## 5. Status Diagrams

The current state diagrams cover:

- **Payment:** `PENDING`, `SUCCESS`, `FAILED`, `CANCELLED`, and `UNKNOWN`, including later reconciliation from `UNKNOWN`.
- **Order item preparation:** `QUEUED`, `PREPARING`, `READY`, `COMPLETED`, and `CANCELLED`.
- **Cancellation request:** `PENDING`, `APPROVED`, and `REJECTED`.
- **Refund:** `PENDING`, `SUBMITTED`, `SUCCESS`, `FAILED`, and `UNKNOWN`, including later reconciliation.

`READY` means that an item is ready for collection. `COMPLETED` means that it has actually been handed over. The role authorized to mark an item as `COMPLETED` is still an open decision.

## 6. Modeling Boundaries and Known Gaps

- Class diagrams describe the proposed domain model; they are not a direct representation of final Django models.
- The ERD is a logical first version. Exact table names, primary-key types, audit fields, delete policies, indexes, and database constraints must be reviewed before migrations.
- The current ERD focuses on the main transactional and relational entities. The single-record `RestaurantSettings` design is shown in the class model and should be considered when the physical schema is finalized.
- The `Order`–`Payment` cardinality is proposed, not irrevocably fixed. The payment gateway and retry/reconciliation behavior may require adjustment.
- The exact status names and allowed transitions must be approved before implementing status-changing services.
- The use-case actor diagram is a simplified flowchart. Detailed preconditions, main flows, alternate flows, and exceptions are documented in `docs/02-requirements/use-cases.en.md`.
- The current diagrams do not represent a separate waiter application or waiter module; neither is included in the MVP scope.

## 7. Recommended Review Before Django Migrations

Before translating this model into Django models and migrations, review and approve:

1. `Order`–`Payment` cardinality and the payment retry strategy.
2. Whether multiple or partial refunds are allowed.
3. The final status enums and permitted transitions for `Order`, `OrderItem`, `Payment`, cancellation, and refund.
4. Snapshot fields required for historical invoices.
5. Foreign-key deletion behavior for customers, catalog records, tables, and staff users.
6. Currency, decimal precision, and amount-rounding rules.
7. Whether `RestaurantSettings` is a singleton row and how its updater is referenced.

Only after these decisions are reviewed should the logical ERD be converted into the physical database schema.
