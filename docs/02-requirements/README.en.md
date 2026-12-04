# Requirements

This section is the reference for MVP requirements. The identifiers `FR` and `BR` are used to reference requirements in design documents, tests, and issues.

## Requirement-Writing Convention

Each requirement must be observable or testable. The terms “must” and “must not” indicate mandatory behavior. Items marked `TBD` do not yet have a final decision.

## Status Values

- `Confirmed`: established by previous project decisions.
- `Proposed`: a design proposal for the MVP that may be reviewed if needed.
- `TBD`: there is not enough information to make a final decision.

## Files

- `functional-requirements.fa.md` / `functional-requirements.en.md`: expected system behavior.
- `business-rules.fa.md` / `business-rules.en.md`: rules that must remain valid even if the UI or technology changes.
- `non-functional-requirements.fa.md` / `non-functional-requirements.en.md`: security, integrity, reliability, performance, and maintainability expectations.
- `use-cases.fa.md` / `use-cases.en.md`: the main interaction scenarios between actors and the system.

## Note on Legacy Identifiers

Some identifier ranges in the early discussions overlapped, particularly for table and restaurant-settings requirements. To avoid ambiguous references, this version uses a unified sequence beginning at `FR-001`. Any existing issue or code comment that refers to an earlier identifier must be updated during migration.
