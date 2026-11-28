# Style card: DDD domain model + feature slices (combined)

**Question it answers:** modeling (DDD) and grouping (slices) together.
**Wins when:** the core domain has complex rules **and** there are many features that should stay
easy to find, add and delete. The common pragmatic choice.
**Main risk:** mapping code and extra domain types that a plain CRUD feature does not need.
**Amount of structure:** medium.

Neutral terms are defined in `../languages.md`.

## Layout (one per bounded context)

```
<context>/
├── domain/          rich model: aggregate root(s) with all business rules, value objects,
│                    domain errors, repository port — framework-free
├── infra/           persistence models, ORM/database code, adapter implementing the port
├── features/
│   ├── <feature-a>/ request shape, handler, endpoint
│   └── <feature-b>/ same shape
└── shared/          response shape, error mapping scoped to this context
```

## Where rules live

On the **aggregate**. Handlers contain no rules: load → call `aggregate.<action>()` → save. There
is no application-service layer between endpoint and repository port — the slice is the use case.

## Dependency rule

```
features/<a> ┐
features/<b> ├──► domain ◄── infra
features/<c> ┘
     └──► shared
```

`domain` is framework-free. Features don't import each other.

## Tests

- Pure aggregate tests (no framework, no database)
- One end-to-end API test per feature

## Recipes

- **Change a shared rule:** edit the aggregate — applies to every feature, no handler changes.
- **Add a capability:** add `features/<new>/` with a handler and an endpoint; add an aggregate
  method only if the capability needs a new rule.

## Grow-into path

From `fdd`: introduce `domain/` with an aggregate, move rules out of handlers into it, have handlers
call it. From `ddd`: replace the application service with one handler per feature.

## Dependency-rule checklist

- [ ] `domain` imports no framework/ORM and no `infra`/`features`/`shared` module
- [ ] no feature imports another feature
- [ ] handlers contain no business-state `if`s — those belong on the aggregate

Automated: `python3 scripts/check_style.py <context-src-dir> --style ddd-fdd`.

## Code reference

Java / Spring Boot: `architecture-patterns/domain-driven-design` for the model and
`architecture-patterns/vertical-slice` (DDD+slices variant) for the features. Other languages:
idioms in `../languages.md`.
