---
name: architecture-patterns
description: >
  Architectural pattern reference for Spring Boot 4 projects: domain-driven design, hexagonal architecture, Clean Architecture, vertical (feature) slices, layered architecture, multi-tenancy, and Spring Modulith. Covers 7 topic(s): domain-driven-design, hexagonal-architecture, clean-architecture, vertical-slice, layered-architecture, multi-tenancy, spring-modulith. Which design style a project uses is decided by the design-style skill; this skill is the code reference for it.
  Resolved by the implementation-guide skill for confirmed Spring Boot 4.x / Java 17+
  contexts, cited from tech-stack playbooks by topic name; each topic can also be read directly.
license: Apache-2.0
compatibility: Claude Code, OpenAI Codex, Google Antigravity 2
---
# Architecture Patterns Skill

Architectural pattern reference for Spring Boot 4 projects: domain-driven design, hexagonal architecture, Clean Architecture, vertical (feature) slices, layered architecture, multi-tenancy, and Spring Modulith.

Choosing *which* design style to use is the `design-style` skill's job; once a style is chosen (or
detected in the codebase), apply the matching topic below. Use one dependency style per
application — Clean or Hexagonal, not both.

## Topics

| Topic | Use when |
|---|---|
| [`domain-driven-design/`](domain-driven-design/SKILL.md) | Domain models, aggregates, value objects, domain events, repositories. |
| [`hexagonal-architecture/`](hexagonal-architecture/SKILL.md) | Ports & adapters — keeping domain code free of Spring/JPA dependencies. |
| [`clean-architecture/`](clean-architecture/SKILL.md) | Clean Architecture rings — entities, interactors with input/output boundaries, presenters, gateways. |
| [`vertical-slice/`](vertical-slice/SKILL.md) | Feature slices ("FDD") — one folder per capability, pure or on a DDD domain model. |
| [`layered-architecture/`](layered-architecture/SKILL.md) | Strict controller/service/repository layer separation — when the project uses or selected the layered style. |
| [`multi-tenancy/`](multi-tenancy/SKILL.md) | Tenant resolution, DB/schema isolation, Hibernate 7 tenancy, reactive tenant context. |
| [`spring-modulith/`](spring-modulith/SKILL.md) | Modular monolith verification — module APIs, dependency rules, reliable module events. |

## Java Version

Ask, don't assume. Before writing or changing Java for this skill:

1. Use the version already confirmed for this project (`tech-stack.md`'s `Language runtime` row, or
   an earlier answer in this session).
2. Otherwise detect it — `build.gradle` toolchain → `.java-version` / `.sdkmanrc` /
   `.tool-versions` → `java -version` — and ask once, detected version first:
   *"Detected Java `<N>` (`<source>`). Use Java `<N>`, or pick another?"* Floor is 17 (Spring Boot 4).
3. Never use a feature newer than the confirmed version (e.g. pattern-matching `switch` and virtual
   threads need 21+). Toolchain: `JavaLanguageVersion.of(<JAVA_VERSION>)`. Full feature table:
   `tech-stack/stacks/java-baseline.md`.

## How to Use

1. Identify which topic above matches the current task.
2. Read that topic's `SKILL.md` for the specific directive and trigger conditions.
3. Check its `examples/` folder for a bad-vs-good comparison, and `templates/` (where present)
   for a copy-paste starting point. Some topics also carry `agents/openai.yaml` for Codex.

## Out of Scope

- Choosing the design style — that's the `design-style` skill.
- Anything outside the 7 topic(s) listed above — this skill covers only Spring Boot 4.x / Java 17+ architecture patterns concerns.
- Choosing whether a project uses this stack at all — that's `tech-stack`'s decision, cited via its playbooks' "Implementation detail" lines.
- Inlining topic content elsewhere — the topic's own `SKILL.md` is the reference; point to it, don't copy it.
