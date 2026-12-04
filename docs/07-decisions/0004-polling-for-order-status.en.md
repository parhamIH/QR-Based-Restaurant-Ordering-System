# ADR-0004: Use Polling for Order Status in the MVP

- **Status:** Proposed

## Context

Customers must be able to see item statuses. The MVP has no confirmed requirement for sub-second real-time updates.

## Options

- REST Polling.
- WebSocket.
- Server-Sent Events.

## Proposal

Use controlled Polling in the MVP. Add WebSocket/SSE only if an operational need is demonstrated and a new decision is recorded.

## Consequences

- Implementation is simpler.
- Display latency depends on the polling interval.
- The implementation must define the interval, backoff, pause behavior for inactive pages, and prevention of overlapping requests.
