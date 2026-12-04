# Staff Access Class Design

This module manages the identity and permissions of internal restaurant users. Customer does not belong to this module; Customer Access owns customer accounts.

## `StaffUser`

**Purpose:** Staff account and access-state information.

**Proposed conceptual fields**
- `id: UUID`
- `username` or `email`: unique sign-in identifier; final choice TBD.
- `password_hash`: only if password authentication is used; hashing must be handled by Django's secure mechanism.
- `is_active: boolean`
- `is_staff: boolean` if Django Admin is used
- `last_login: datetime | null`
- `created_at`, `updated_at`

**Behaviors**
- `authenticate(credentials)`
- `deactivate()` / `activate()`
- `has_permission(permission_code)`

In the actual implementation, prefer Django's User model and built-in authentication/permissions. Extend it with a custom domain model only when additional fields are genuinely required.

## `Role`

**Fields:** `id`, `name`, `code`, `description`, `is_active`.  
**Behaviors:** `assign_to(staff_user)`, `revoke_from(staff_user)`, `grant_permission(permission)`, `revoke_permission(permission)`.

Current operational roles:
- `KITCHEN_STAFF`
- `MANAGER`

These roles represent operational needs. Do not create two separate modules merely because there are two roles.

## `Permission`

**Fields:** `id`, `code`, `name`, `description`.  
Example permission codes: `orders.view_kitchen_queue`, `orders.change_item_status`, `catalog.manage`, `tables.manage`, `settings.manage`, `cancellations.review`.

## Relationships

- StaffUser has a many-to-many relationship with Role.
- Role has a many-to-many relationship with Permission.
- StaffUser may be recorded as `changed_by` in Order and OrderItem history records.

```mermaid
classDiagram
    class StaffUser {
      UUID id
      string username
      bool is_active
      datetime last_login
      authenticate()
      activate()
      deactivate()
      has_permission()
    }
    class Role {
      UUID id
      string code
      string name
      bool is_active
      assign_to()
      grant_permission()
    }
    class Permission {
      UUID id
      string code
      string name
    }
    StaffUser "*" -- "*" Role
    Role "*" -- "*" Permission
```

## Open Decisions

- Session or JWT authentication.
- Staff sign-in identifier: Username, Email, or a combination.
- Whether a Manager may also hold kitchen permissions.
- Use Django Groups/Permissions directly or create a custom Role model.

## Security Rules

- Access control must be enforced on the backend.
- Hiding a button in the frontend is not a substitute for a permission check.
- Order-status and Refund changes must record the actor and timestamp.
