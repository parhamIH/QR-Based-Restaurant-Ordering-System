# ADR-0007: مدل کاربر سفارشی (Custom User Model)

- Status: Accepted
- Date: 2026-12-05

## Context

The application requires a shared identity system for
customers, restaurant staff, and managers.

Phone-number-based authentication is required for customers.

Django's default User model uses username as its
main identification field and does not directly
represent the application's requirements.

## Decision

We will extend Django's AbstractUser and implement
a custom User model in the Identity application.

The phone_number field will be:

- Required
- Unique
- Stored in E.164 format

The username field will be removed.

Phone number will be configured as USERNAME_FIELD.

The model will retain Django's built-in groups,
permissions, and administrative fields.

## Consequences

Positive:

- A shared identity model across user types.
- Phone-number-based authentication.
- Compatibility with Django's permission system.
- Flexibility for future authentication requirements.

Trade-offs:

- A custom UserManager is required.
- Authentication forms and administrative forms
  must support the custom model.
- The custom user model must be configured before
  initial database migrations.