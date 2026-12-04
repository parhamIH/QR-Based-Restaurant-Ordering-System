# Git Workflow

## Branches in the Project

According to the state reported on 2026-12-04, these branches have been created:

- `main`
- `docs/system-design-baseline`
- `feature/backend-foundation`
- `feature/catalog`
- `feature/customer-auth`
- `feature/frontend-foundation`
- `feature/orders`
- `feature/payments`

The existence of a branch does not mean that its feature has been implemented or completed. Branch status must be assessed from commits and pull requests.

## Naming Convention

- `feature/<name>` — new feature.
- `fix/<name>` — bug fix.
- `refactor/<name>` — restructuring without changing expected behavior.
- `test/<name>` — tests.
- `docs/<name>` — documentation.
- `chore/<name>` — maintenance and configuration tasks.

## Suggested Commit Messages

Use Conventional Commits:

```text
feat(catalog): add food listing endpoint
fix(orders): reject unpaid orders in kitchen queue
docs(requirements): clarify cancellation rules
test(payments): cover duplicate callback handling
chore(backend): configure PostgreSQL environment
```

## Workflow

1. Branch from an up-to-date base branch.
2. Keep one clear goal in each branch.
3. Commit small, reviewable changes.
4. Run relevant tests.
5. Update affected documentation.
6. Merge the branch into its target after review.

## Note on the Reported Current State

The documentation branch `docs/system-design-baseline` was reported as one commit ahead of `origin/main`. After replacing the empty files with this documentation set, the new changes must be committed. Before pushing, ensure that no secret file such as `.env` is staged.
