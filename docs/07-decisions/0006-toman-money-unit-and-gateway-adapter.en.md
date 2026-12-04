# ADR-0006: Toman as the Internal Monetary Unit and the Payment Gateway Adapter Boundary

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

Menu prices, order snapshots, and transaction amounts need one consistent internal unit. An external payment gateway may expect an amount in a different unit (for example, Toman or Rial). Using Float or scattering unit conversions across modules can cause amount mismatches and reconciliation errors.

## Decision

1. **Toman** is the internal unit for all domain monetary values.
2. All monetary values use `DecimalField(max_digits=15, decimal_places=0)`; negative values and fractional Toman amounts are rejected.
3. The API exposes money as a numeric string with `currency: "TOMAN"`. This is an application-level unit marker, not an official ISO 4217 code.
4. Each Order has exactly one logical Payment; retries are recorded as multiple PaymentAttempt rows for that same Payment.
5. Conversion to a Provider's amount unit occurs only in the Payment Gateway Adapter. If the Provider's official documentation requires Rial, the conversion factor is 10.
6. The amount and unit sent to the Provider are persisted on PaymentAttempt so Verify and Reconciliation use the exact same values.
7. The MVP supports full refunds only, with at most one Refund per Payment.

## Consequences

- Orders and Payments remain independent of the unit expected by a specific gateway.
- Float arithmetic and implicit monetary rounding are avoided.
- A Provider still has to be selected before its concrete Request, Verify, Callback, amount limits, and Refund details can be documented.
- If multi-currency, fractional Toman, partial refunds, or multiple refunds are needed, this ADR and the schema must be revisited.

## Rejected Options

- Float for monetary amounts: rejected because of binary floating-point precision risks.
- Rial as the internal storage unit: rejected because the selected business and product unit is Toman.
- Performing Toman/Rial conversion in Views or Orders: rejected because provider-specific logic would become scattered; conversion stays in the Adapter.
