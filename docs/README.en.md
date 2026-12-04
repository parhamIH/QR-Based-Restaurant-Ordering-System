# QR-Based Restaurant Ordering System — Documentation Index

**Project:** QR-Based Restaurant Ordering System  
**Documentation version:** `0.3.0-bilingual`  
**Status:** Reconstructed bilingual engineering baseline  
**Last updated:** 2026-12-04

This folder is the engineering-documentation reference for the project. It preserves product decisions, requirements, the domain model, architecture, API design, and development practices. It is not a substitute for the code and does not freeze every implementation detail prematurely.

> **Source note:** The earlier documentation files in the local project were empty. This set was reconstructed from project decisions available from the earlier design discussions; it is not a word-for-word transcript of every prior conversation. Details that were unavailable or not finally decided are marked as `TBD` or `Proposed` rather than being presented as confirmed decisions.

## Language Versions

Each substantive document is provided in two files:

- `*.fa.md` — Persian version.
- `*.en.md` — English version.

The Markdown and Mermaid diagrams are kept structurally aligned. Technical class names, field names, status values, API paths, and code identifiers remain unchanged between languages.

## Documentation Map

| Folder | Contents |
|---|---|
| `01-project` | Project overview, MVP scope, and glossary |
| `02-requirements` | Functional requirements, business rules, NFRs, and use cases |
| `03-planning` | Delivery sequence, dependencies, and implementation-entry criteria |
| `04-architecture` | Architecture style, modules, project structure, and technology decisions |
| `05-modeling` | Domain model, module class designs, class diagrams, ERD, and status lifecycles |
| `06-system-design` | Workflows, API outline, and component diagrams |
| `07-decisions` | Architecture Decision Records (ADRs) |
| `08-operations` | Git, Docker, and versioning practices |

## Baseline Decisions

- **Confirmed:** Core QR ordering flow, payment before kitchen visibility, persistent customer account with verified mobile number, independent orders, optional quantity-based add-ons, item-level preparation status, Modular Monolith, and React/Django/PostgreSQL stack.
- **Proposed for the MVP:** REST Polling for status updates, Docker Compose for development, and server-side validation during checkout.
- **Open/TBD:** Staff authentication method (Session or JWT), expiration of unpaid orders, business hours crossing midnight, the role allowed to record `COMPLETED`, gateway-specific details, and numeric NFR targets.

## Working Principle

Record a new requirement or decision in these documents first, then update the design and code accordingly. Documentation must remain synchronized with implementation.
