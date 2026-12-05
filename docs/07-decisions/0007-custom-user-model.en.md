# ADR-0007: Custom User Model

- **Status:** Accepted
- **Date:** 2026-12-05

## 1. Context

The application requires a shared identity system for customers, restaurant staff, and managers.

Phone-number-based identification is required for customer authentication. Django's default User model uses `username`, which does not directly match this requirement.

## 2. Decision

The project extends Django's `AbstractUser` and implements a custom User model in the `identity` application.

The `username` field is removed and `phone_number` becomes the primary authentication identifier.

Django configuration:

`AUTH_USER_MODEL = "identity.User"`

The phone number is required, unique, and stored in E.164 format.

The model includes `phone_verified_at` to record successful phone verification.

A custom UserManager handles regular-user and superuser creation.

## 3. Permissions

The model retains Django's built-in permission system:

- `is_staff`: allows access to Django Admin.
- `is_superuser`: grants all Django permissions.
- `groups`: supports grouping users by access responsibilities.
- `user_permissions`: supports explicit user permissions.

Business roles should not automatically be treated as Django superusers.

## 4. Responsibilities

The Identity module owns the shared User model and its core identity fields.

Customer authentication workflows, including OTP generation and verification, belong to the `customer_auth` application.

Staff-specific access policies will be implemented separately.

OTP challenges are temporary state and are not stored as persistent User-related database records.

## 5. Consequences

Benefits:

- Phone-number-based identity.
- One shared user model across customer and staff accounts.
- Compatibility with Django's permission system.
- Flexibility for future authentication methods.

Trade-offs:

- A custom UserManager is required.
- Authentication and administration forms must support the custom model.
- `AUTH_USER_MODEL` must be configured before the initial database migration of a new project database.

## 6. Implementation

Application: `backend/apps/identity/`

Main components:

- `models.py`
- `managers.py`
- `validators.py`
- `admin.py`
- `tests.py`