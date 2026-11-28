# Style card: Hexagonal Architecture (Ports and Adapters)

**Question it answers:** How does the core talk to the outside world? (dependency axis — the edge)
**Wins when:** the application talks to several external systems (database, broker, email, other
APIs) or is driven by several kinds of clients (HTTP, queue consumer, CLI, scheduler), and each
should be a replaceable plug.
**Main risk:** many small port interfaces — ceremony for a small CRUD service.
**Amount of structure:** medium to high.

Origin: Alistair Cockburn (2005). The hexagon is a drawing convention; it has nothing to do with six
sides. Neutral terms are defined in `../languages.md`.

## Layout

```
<app>/
├── domain/                      core model: aggregates, value objects, domain errors — framework-free
├── application/
│   ├── port/in/                 driving ports: <action> use case, <thing> query (+ command shapes)
│   ├── port/out/                driven ports: save/load <x>, <x> notification, …
│   └── service/                 application service(s) implementing driving ports, using only driven ports
└── adapter/
    ├── in/<channel>/            driving adapters: http, queue consumer, cli, scheduler
    └── out/<system>/            driven adapters: persistence, notification, http client, …
```

Variant: ports under `domain/port/in|out`. Pick one placement per application and keep it. In Go,
driven ports are interfaces declared in the consuming package — the idiomatic form of this style.

## Where rules live

In the **domain model**. The application service loads via a driven port, calls domain methods,
saves via a driven port, and notifies through another driven port.

## Dependency rule

```
adapter.in ──► port.in ──► core ◄── port.out ◄── adapter.out
```

The core owns both port sets and never depends on adapters. A driving adapter depends on the
inbound port, **never on the service implementation**. One adapter may implement several ports.

## Request flow

http adapter maps the request → command → `<action>_use_case.<action>(command)` → service drives
domain → `save_<x>_port.save(...)` → `<x>_notification_port.<event>(...)` → adapter maps the result.

## Tests

- Domain tests (no framework)
- Service tests through inbound ports with in-memory driven adapters — no web, database or DI container
- One end-to-end API test through the real stack

## Recipes

- **Change a shared rule:** edit the domain model.
- **Add a capability:** new inbound port + implement it in the service + expose it in a driving
  adapter. Add a driven port and adapter only if it needs a new external dependency.
- **Replace a technology:** write a new adapter for the same port; the core does not change.

## Dependency-rule checklist

- [ ] `domain` imports no framework/ORM; `domain` and `application` import no `adapter` module
- [ ] driving adapters import inbound ports, never the service implementation
- [ ] every external system is reached only through a driven port

Automated: `python3 scripts/check_style.py <src-dir> --style hexagonal`.

## Code reference

Java / Spring Boot: `architecture-patterns/hexagonal-architecture` (+ `architecture-patterns/domain-driven-design`
for a "DDD core in Hexagonal"). Other languages: idioms in `../languages.md`.
