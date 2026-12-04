# Tables and Restaurant Settings Class Design

## 1. `RestaurantTable`

**Proposed conceptual fields**
- `id: UUID`
- `name` or `table_number: string` — display identifier such as a table number
- `qr_token: string` — random and unique token; the QR payload should not expose a guessable primary key alone
- `is_active: boolean`
- `created_at`, `updated_at`
- `deactivated_at: datetime | null`

**Behaviors**
- `generate_qr_payload()`
- `resolve_by_token(token)` in a Service/Manager
- `activate()` / `deactivate()`
- `rotate_qr_token()` only through a deliberate management flow

**Rules**
- The QR code is permanent and does not change when the menu or orders change.
- The QR token must be unique and unguessable.
- Deactivating a table blocks new checkouts; historical Orders are not deleted or detached.
- A printable QR may contain a public URL with the token; the final URL will be specified after the domain is configured.

## 2. `RestaurantSettings`

The MVP uses one logical restaurant-settings record.

**Proposed conceptual fields**
- `id`
- `opening_time: time`
- `closing_time: time`
- `orders_enabled: boolean`
- `timezone: string`
- `updated_at: datetime`
- `updated_by: FK(StaffUser) | null`

**Behaviors**
- `update_business_hours(opening_time, closing_time)`
- `enable_orders()`
- `disable_orders()`
- `is_within_business_hours(now)`
- `can_accept_new_order(now)`

**Key Rule**

`can_accept_new_order(now)` returns True only when `orders_enabled` is enabled and the restaurant-local time is within the business-hours window.

**Hours Crossing Midnight:** It has not yet been decided whether `closing_time` may be earlier than `opening_time` and represent a window extending into the following day. Implementation must not assume this behavior implicitly before a decision is made.

## Class Diagram

```mermaid
classDiagram
    class RestaurantTable {
      UUID id
      string table_number
      string qr_token
      bool is_active
      datetime deactivated_at
      generate_qr_payload()
      activate()
      deactivate()
      rotate_qr_token()
    }
    class RestaurantSettings {
      int id
      time opening_time
      time closing_time
      bool orders_enabled
      string timezone
      datetime updated_at
      update_business_hours()
      enable_orders()
      disable_orders()
      is_within_business_hours()
      can_accept_new_order()
    }
    class StaffUser
    StaffUser "0..1" --> "0..*" RestaurantSettings : updated_by
    RestaurantTable "1" --> "0..*" Order : used by
```

## Open Decisions

- Overnight hours and holiday policy.
- Support for multiple branches/restaurants in the future; current scope is a single restaurant.
- Whether a manager may rotate a QR code and when the previous QR becomes invalid.
