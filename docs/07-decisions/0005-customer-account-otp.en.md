# ADR-0005: Persistent Customer Account with OTP Authentication

- **Status:** Accepted

## Context

Customers must be able to view their purchase history after placing orders. Authentication should not require creating a password or going through a complicated registration flow.

## Decision

The verified mobile number is the key for a Customer account. The first successful verification creates the Customer; later sign-ins retrieve the same account. Menu browsing is public, while ordering and order-history access require authentication.

## Consequences

- Customer is a persistent entity, not merely a Guest.
- The mobile number must be normalized and unique.
- Order access must be restricted to the owning Customer.
- OTP policy (length, expiry, retry, rate limit, and token/session) must be specified before release.

## OTP Authentication Implementation

The operational OTP policy and temporary challenge
storage are defined in ADR-0008.

Temporary OTP data is stored in Redis, while
persistent customer account information remains
in PostgreSQL.