# Style card: Domain-Driven Design (DDD)

**Question it answers:** How do we model the business? (modeling axis)
**Wins when:** business rules are complex and change often; several teams share one system; the
system may later split into services (bounded contexts become service boundaries).
**Main risk:** over-modeling a simple domain — ceremony with no rules to protect.
**Amount of structure:** medium.

Neutral terms (module, port, framework-free, persistence model) are defined in `../languages.md`.

## Layout (one copy per bounded context)

```
<context>/
├── domain/          aggregate roots, entities, value objects, domain errors,
│                    repository port — framework-free
├── application/     one service per aggregate: load → call aggregate method → save
├── infra/           persistence models, ORM/database code, adapter implementing the repository port
└── api/             HTTP/RPC handlers, request/response shapes, error mapping
```

## Where rules live

Invariants live **on the aggregate** (e.g. `<Aggregate>.cancel()` rejects an illegal state). The
application service holds no business rule — it orchestrates. A rule spanning aggregates goes into
a domain service in `domain/`.

## Dependency rule

```
api ──► application ──► domain ◄── infra
```

`domain` depends on nothing outside itself and imports no framework. The domain model and the
persistence model are **separate types**; the infra adapter maps both ways. "Customer" in one
context is not the same type as "Customer" in another.

## Building blocks

Aggregate root, entity, value object, repository port, domain event, domain service.

## Tests

- Pure aggregate tests with the plain unit-test runner — no framework, no database (main payoff)
- One end-to-end API test per use case through the real stack

## Recipes

- **Change a shared rule:** edit the aggregate or a value object — one place, every use case benefits.
- **Add a capability:** a method on the aggregate (if it needs a rule) + an application service
  method + an API endpoint — touches several modules.

## Dependency-rule checklist

- [ ] `domain` imports no framework, ORM, web or DI library, and no `application`/`infra`/`api` module
- [ ] `application` imports neither `api` nor `infra`
- [ ] persistence models are not used as domain types

Automated: `python3 scripts/check_style.py <context-src-dir> --style ddd` (languages in `../languages.md`).

## Code reference

Java / Spring Boot: `architecture-patterns/domain-driven-design`, plus `persistence/spring-data-jpa`
for the infra mapping. Other languages: idioms in `../languages.md`.
