# Changelog

## [0.3.0-bilingual] - 2026-12-04

### Added
- Created separate Persian and English versions for all core project documents using the `.fa.md` and `.en.md` suffixes.
- Added language indexes and matching links to make the correct version easy to find.
- Preserved class names, fields, status values, API paths, and Mermaid relationship structures across both languages.
- Added a Persian version of the diagram and relationship guide.

### Notes
- The Persian versions preserve the previously reconstructed Persian documents.
- The English versions translate the Persian documents; `TBD` and `Proposed` items intentionally remain open/proposed decisions.

## [0.2.1-bilingual-diagram-guide] - 2026-12-04

### Added
- Added an English diagram guide covering Mermaid blocks, class relationships, ERD associations, workflows, and modeling limitations.

## [0.2.0-reconstructed] - 2026-12-04

### Added
- Reconstructed the project documentation from decisions recorded in previous design discussions.
- Unified requirement identifiers to prevent overlapping ranges.
- Recorded TBD items and open decisions instead of assuming unspecified values.
- Added customer OTP and order-status Polling ADRs.

### Notes
- This version is not a word-for-word transcript of all previous conversations; it is a reconstruction from the project information available.
- Dockerfiles and docker-compose have not yet been created; only their strategy is documented.
