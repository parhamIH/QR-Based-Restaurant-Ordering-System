# Changelog

## [0.4.0-financial-design] - 2026-12-04

### Added
- Fixed Toman as the internal unit for all monetary amounts.
- Defined `DecimalField(max_digits=15, decimal_places=0)` for internal amounts and prohibited Float, negative values, and fractional Toman.
- Defined the API money contract as numeric strings with `currency: "TOMAN"`.
- Defined the Gateway Adapter boundary and provider-side unit conversion; Toman-to-Rial uses a factor of 10 when required by the Provider.
- Persisted the provider amount/unit on each PaymentAttempt and defined Verify/Reconciliation rules.
- Fixed the one-to-one Order/Payment relationship and retries through PaymentAttempt.
- Fixed full refunds only, with at most one Refund per Payment in the MVP.
- Added bilingual financial design documentation and ADR-0006.

### Changed
- Updated ERD, Class Design, Domain Model, API Outline, Business Rules, NFR, and Glossary in both languages.
- Removed duplicate `Order.paid_at`; `Payment.paid_at` is the authoritative payment timestamp.

### Still Open
- Selection of the actual Provider and validation of the Adapter against its official documentation.
- Provider-dependent timeout/expiry and exact reconciliation behavior.

## [0.3.0-bilingual] - 2026-12-04

### Added
- Created independent Persian and English versions of all main project documents using `.fa.md` and `.en.md` suffixes.
- Added language indexes and corresponding links.
- Kept class names, fields, statuses, API paths, and Mermaid relationships aligned between both languages.
- Added a Persian version of the diagram and relationship guide.

### Notes
- Persian content was preserved from the reconstructed documents.
- English documents translate the Persian documents; `TBD` and `Proposed` items intentionally remain open/proposed.

## [0.2.1-bilingual-diagram-guide] - 2026-12-04

### Added
- Added an English diagram guide covering Mermaid blocks, class relationships, ERD, workflows, and modeling limitations.

## [0.2.0-reconstructed] - 2026-12-04

### Added
- Reconstructed project documentation from decisions recorded during prior design discussions.
- Normalized requirement identifiers to reduce overlap.
- Recorded TBD/open decisions rather than inventing unspecified values.
- Added ADRs for customer OTP and order-status polling.

### Notes
- This is not a word-for-word transcript of all previous conversations; it is a reconstruction from the project information available.
- Dockerfiles and docker-compose have not yet been created; only the strategy is documented.
