# ADR-0003: Successful Payment Before Kitchen Visibility

- **Status:** Accepted
- **Date:** 2026-12-04 (recorded in the documentation set)

## Context

The restaurant does not want unpaid orders to enter preparation operations. The payment gateway is external, and payment results may be reported to the backend as failed, unknown, or duplicated.

## Decision

An order becomes visible in the Kitchen Queue only after the backend successfully verifies the payment. A browser redirect/return from the gateway is not, by itself, proof of payment.

## Implementation Requirements

- The backend must verify the result through the provider's official mechanism.
- Callbacks/webhooks must be idempotent.
- Unpaid orders must not be returned by kitchen queries.
- An unknown result must not be interpreted as success.
- Order, Payment, and Attempt records must be recoverable after an intermediate failure.

## Consequences

- Orders and Payments require coordinated interaction.
- The UI must display pending, failed, and successful payment states.
- Timeout and pending-order policies must be specified; the expiration period is still TBD.
