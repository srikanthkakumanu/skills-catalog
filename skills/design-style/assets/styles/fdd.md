# Style card: Feature slices ("FDD", vertical slices)

**Question it answers:** How do we group code? (grouping axis)
**Wins when:** the app is CRUD-heavy or dashboard-style; the team is small; delivery speed and the
ability to delete a feature cleanly matter more than a rich model.
**Main risk:** rules duplicated across features; shared concepts drift apart.
**Amount of structure:** low.

> "FDD" here means feature-based code organization, not Feature-Driven Development, the Agile
> process (Coad, 1997).

Neutral terms are defined in `../languages.md`.

## Layout

```
<app>/
├── <feature-a>/     request shape, handler (validation, rules, persistence), endpoint
├── <feature-b>/     same shape
└── shared/          only what every feature truly needs: persistence models, data access,
                     shared response shape, errors, error mapping scoped to this app
```

One module per user-facing capability, named after it (`place_order/`, `approve-claim/`,
`approveclaim` — follow the language's naming convention).

## Where rules live

Each **handler** owns its own validation and rules. Shared persistence models are plain data.
Each slice may pick its own depth — a direct query in one, a richer model in another.

## Dependency rule

```
<feature-a> ─┐
<feature-b> ─┼──► shared ──► ORM / web framework
<feature-c> ─┘
```

Features never import each other. Handlers use the ORM and framework directly — the accepted
trade-off of this style.

## Tests

One end-to-end API test per feature. Business logic is not tested without the framework/database —
move to `ddd-fdd` when that starts to hurt.

## Recipes

- **Add a capability:** add one module with a handler and an endpoint.
- **Change a shared rule:** edit every handler that applies it, or move it into `shared/`. When this
  happens repeatedly, grow into `ddd-fdd`.
- **Delete a capability:** delete its module.

## Dependency-rule checklist

- [ ] no feature module imports another feature module
- [ ] `shared/` holds only what every feature needs — no hidden service layer

Automated: `python3 scripts/check_style.py <src-dir> --style fdd`.

## Code reference

Java / Spring Boot: `architecture-patterns/vertical-slice`. Frontend apps: `frontend/` topics
(feature folders). Other languages: idioms in `../languages.md`.
