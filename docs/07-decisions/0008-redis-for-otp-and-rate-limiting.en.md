# ADR-0008: Use Redis for OTP and Rate Limiting

- Status: Accepted
- Date: 2026-12-05

## 1. Context

The system uses phone-number-based OTP authentication for customers.

OTP challenges are temporary authentication states that expire after a short period.

Storing these temporary records in PostgreSQL would require additional expiration and cleanup mechanisms.

A dedicated temporary storage solution is therefore needed.

## 2. Decision

Redis will be used as the Temporary State Store for OTP challenges and rate-limiting operations.

PostgreSQL remains the primary database and the source of truth for persistent business data.

## 3. OTP Policies

- OTP length: 6 digits
- OTP expiration: 120 seconds
- Resend cooldown: 60 seconds
- Maximum verification attempts per challenge: 5
- Delivery method: SMS
- OTP usage: Single-use

## 4. Data Stored in Redis

- Temporary OTP challenge identifier
- HMAC digest of the OTP
- Failed verification attempt counter
- Challenge expiration through TTL
- OTP resend cooldown
- Rate-limiting counters based on phone number and IP address

Phone numbers will not be exposed directly in Redis key names. A keyed HMAC-derived identifier will be used instead.

OTP values must never be stored in plaintext or written to application logs.

## 5. Security Considerations

- Generate OTP codes using a cryptographically secure random generator.
- Store an HMAC digest instead of the original OTP.
- Keep cryptographic secrets outside Redis.
- Use constant-time digest comparison.
- Consume OTP challenges atomically to prevent concurrent reuse.
- Enforce verification attempt limits.
- Apply rate limits based on phone number and IP address.
- Restrict network access to Redis.

OTP verification and consumption must be performed atomically.

## 6. Storage Responsibilities

### Redis

Responsible for temporary authentication state and rate-limiting data.

### PostgreSQL

Responsible for persistent information, including users, identity information, and phone verification timestamps.

Redis is not a replacement for PostgreSQL and will not store persistent business entities.

## 7. Consequences

Benefits:

- No need for persistent OTP challenge records.
- Automatic expiration through TTL.
- Fast access to temporary authentication state.
- Support for atomic operations.
- Shared storage for rate limiting.

Trade-offs:

- Redis becomes an additional infrastructure dependency.
- OTP operations must fail closed when Redis is unavailable; they must not fall back to PostgreSQL.
- A Redis restart may invalidate active OTP challenges, requiring customers to request new codes.
- Production availability and persistence policies must be evaluated separately.

## 8. Scope

This decision covers temporary OTP storage and rate limiting only.

User accounts, orders, payments, and other persistent business data remain in PostgreSQL.