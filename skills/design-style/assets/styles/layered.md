# Style card: Layered (controller / service / repository)

**Question it answers:** the traditional default — group by technical layer, with no domain-model
or dependency-inversion commitment.
**Wins when:** the codebase already uses it, or a small service has few rules and no need for
framework independence. Not one of the source guide's four styles; kept because it is the most
common existing layout (Spring MVC, Rails-style MVC, NestJS, ASP.NET MVC, Django apps).
**Main risk:** business logic piles up in services around anemic persistence models; the database
and framework leak into every rule.
**Amount of structure:** low.

Neutral terms are defined in `../languages.md`.

## Layout

```
<app>/
├── controller(s)/   HTTP handlers, one per resource
├── service(s)/      business logic
├── repository(ies)/ data access
├── model(s)/        persistence models
├── dto/             request/response shapes
└── config/          framework configuration, wiring
```

## Where rules live

In **services**. Models are persistence models.

## Dependency rule

```
controller ──► service ──► repository ──► model
```

Controllers never call repositories directly; lower layers never import upper ones.

## Tests

Service unit tests with a fake repository; controller tests with the framework's test client;
repository tests against a real database; one integration test per flow.

## Recipes

- **Change a shared rule:** edit the service method(s) that apply it.
- **Add a capability:** endpoint + service method + repository query if needed.
- **Grow out of it:** move rules from services onto a domain model (→ `ddd`), or regroup by
  feature (→ `fdd` / `ddd-fdd`).

## Dependency-rule checklist

- [ ] controllers never import repositories
- [ ] services never import controllers; repositories never import services or controllers
- [ ] models import nothing from the layers above

Automated: `python3 scripts/check_style.py <src-dir> --style layered`.

## Code reference

Java / Spring Boot: `architecture-patterns/layered-architecture`. Other languages: idioms in
`../languages.md`.
