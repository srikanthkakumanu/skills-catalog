# Style card: Clean Architecture

**Question it answers:** Which way do dependencies point? (dependency axis — strict rings)
**Wins when:** frameworks, databases or delivery mechanisms must stay replaceable, and use cases
must be testable with no web framework, database or DI container. Long-lived applications.
**Main risk:** many small types and boundaries — heavy ceremony for simple CRUD.
**Amount of structure:** high.

Origin: Robert C. Martin (2012; book 2017). "Clean Code" is the book about readable code; this is
Clean **Architecture**. Neutral terms are defined in `../languages.md`.

## Layout

```
<app>/
├── entity/                  ring 1 — enterprise rules, framework-free: entities, value objects,
│                            business-rule error
├── usecase/                 ring 2 — application rules, framework-free (no DI annotations/decorators)
│   ├── port/<x>_gateway     outbound port owned by this ring
│   ├── common/              result shapes, output boundaries, not-found error
│   └── <usecase>/           request, input boundary, interactor
├── adapter/                 ring 3 — interface adapters
│   ├── web/                 endpoint, presenter(s), view model, error mapping
│   └── persistence/         persistence models, ORM code, gateway implementation
└── config/                  ring 4 — composition root: builds interactors with their gateways
```

## Where rules live

Enterprise rules on **entities**; application rules for one action in that action's **interactor**.
Interactors hand plain result data (not entities) to the outside.

## Dependency rule

```
config / frameworks ──► adapter ──► usecase ──► entity      (only inward)
```

An inner ring never imports an outer one. The gateway port lives in `usecase/port`; the persistence
adapter implements it from outside. Transactions are applied by the outer rings (a decorator in
`config/`, or inside the gateway) — never inside the interactor.

## Building blocks

Entity, interactor (one per use case), input boundary (called by the endpoint), output boundary
(called by the interactor), presenter (one per request — holds the result, builds the view model),
gateway.

## Request flow

endpoint builds request + presenter → `input_boundary.execute(request, presenter)` → interactor
drives entities → `gateway.save(...)` → interactor calls `presenter.present(result)` → endpoint
returns the presenter's view model.

## Tests

- Entity tests (no framework)
- Interactor tests against an in-memory gateway — no web, database or DI container
- One end-to-end API test through the real stack

## Recipes

- **Change a shared rule:** edit the entity. A rule for one action only: edit that interactor.
- **Add a capability:** new `usecase/<new>/` (request, input boundary, interactor) + an endpoint +
  wiring in `config/`.

## Dependency-rule checklist

- [ ] `entity` and `usecase` import no framework, ORM, web or DI library
- [ ] `entity` imports nothing from `usecase`/`adapter`/`config`; `usecase` nothing from `adapter`/`config`
- [ ] interactors return result data, never entities

Automated: `python3 scripts/check_style.py <src-dir> --style clean`. In C#/Kotlin/Java, one
project/module per ring makes this a compile-time guarantee.

## Code reference

Java / Spring Boot: `architecture-patterns/clean-architecture` (+ `architecture-patterns/domain-driven-design`
for a "DDD core in Clean"). Other languages: idioms in `../languages.md`.
