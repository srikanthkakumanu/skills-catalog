# Language & Framework Idiom Map

The style cards describe structure in neutral terms — **module** (package, namespace, folder),
**port** (an interface the core owns), **framework-free core** (no web, ORM, or DI-container
imports), **persistence model** (the ORM/database record, separate from the domain model). This
file says how to express those terms in each language. Load only the row for the target language.

## Detect the language and framework

First hit wins; if nothing is found and the requirement names none, ask once.

| Marker file / text | Language | Framework hints (dependency names) |
|---|---|---|
| `build.gradle(.kts)`, `pom.xml` | Java or Kotlin (`*.kt` present) | `spring-boot`, `quarkus`, `micronaut`, `ktor` |
| `pyproject.toml`, `requirements*.txt`, `setup.py` | Python | `fastapi`, `django`, `flask`, `sqlalchemy` |
| `package.json` + `tsconfig.json` | TypeScript (else JavaScript) | `@nestjs/core`, `express`, `fastify`, `next`, `prisma`, `typeorm` |
| `go.mod` | Go | `gin`, `echo`, `fiber`, `chi`, `gorm` |
| `*.csproj`, `*.sln` | C# (.NET) | `Microsoft.AspNetCore`, `Microsoft.EntityFrameworkCore` |
| `Cargo.toml` | Rust | `axum`, `actix-web`, `diesel`, `sqlx` |
| `Gemfile`, `composer.json`, `mix.exs`, … | Ruby, PHP, Elixir, … | — use the "Any other language" row |

Ask: *"Detected `<language>` `<version>` with `<framework>` (`<source>`). Design for it, or another
language/framework?"* For **Java**, the catalog's version rule applies on top (see `SKILL.md`).

## Idioms per language

| Concept | Java / Kotlin | Python | TypeScript / JS | Go | C# / .NET | Rust |
|---|---|---|---|---|---|---|
| Module unit | package | package (dir + `__init__.py`) / module | folder (+ `index.ts` barrel) | package (dir) | namespace + folder | module (`mod.rs` / file) |
| Port (interface owned by core) | `interface` | `typing.Protocol` or `abc.ABC` | `interface` / `type` | `interface` declared by the consumer | `interface` | `trait` |
| Value object | `record` / `data class` | `@dataclass(frozen=True)` | `readonly` type + factory / class with private ctor | struct + constructor func, unexported fields | `record` / `readonly record struct` | struct + `impl`, no `pub` fields |
| Aggregate invariant | method that throws | method that raises a domain exception | method that throws / returns `Result` | method returning `error` | method that throws | method returning `Result<_, DomainError>` |
| Framework-free core means no | Spring, JPA/Hibernate, Quarkus, Micronaut | FastAPI, Django, Flask, SQLAlchemy, Starlette | NestJS, Express, Fastify, Next, Prisma, TypeORM, Mongoose | `net/http`, gin, echo, fiber, gorm, `database/sql` | ASP.NET Core, EF Core, `System.Data` | axum, actix, rocket, diesel, sqlx, tokio |
| Wiring (composition root) | Spring `@Configuration` / Koin | `main.py` / app factory / `dependency-injector` | NestJS module / `main.ts` factory | `main.go` / `cmd/` | `Program.cs` DI registration | `main.rs` |
| Persistence model | JPA `@Entity` | SQLAlchemy / Django model | Prisma / TypeORM entity | gorm model / row struct | EF Core entity | diesel/sqlx row struct |
| Unit test, no framework | JUnit | pytest | Vitest / Jest | `go test` | xUnit / NUnit | `cargo test` |
| File naming | `PascalCase.java` | `snake_case.py` | `kebab-case.ts` or `camelCase.ts` | `snake_case.go`, lowercase packages | `PascalCase.cs` | `snake_case.rs` |
| Catalog code reference | `architecture-patterns/<topic>` (Spring Boot) | `implementation-guide/conventions/python/language-conventions.md` | `frontend/` topics for UI apps | — | — | — |
| `check_style.py --lang` | `java`, `kotlin` | `python` | `typescript` (also `.js`) | `go` | `csharp` | not supported — review by hand |

## Language notes

- **Go:** keep packages small and named for what they provide (`order`, `postgres`), not
  `utils`. Interfaces live with the consumer, which is exactly a port owned by the core. Use
  `internal/` to stop adapters being imported from outside. Feature slices map naturally to one
  package per capability.
- **Python:** a framework-free domain may still use `dataclasses`, `enum` and `typing`. Pydantic in
  the domain is a team decision — treat it as a framework dependency unless the user says otherwise.
- **TypeScript:** enforce boundaries with path aliases plus `eslint-plugin-boundaries` or
  `dependency-cruiser` in CI, in addition to `check_style.py`. NestJS modules can be one per
  bounded context or one per feature slice.
- **C#:** one project (`.csproj`) per ring/layer makes the dependency rule a compile-time
  guarantee (`Domain` references nothing; `Infrastructure` references `Application`).
- **Kotlin:** same as Java; Gradle modules per ring enforce the rule at build time.
- **Frontend apps:** DDD and Hexagonal rarely pay off in the UI layer. Feature slices
  (`features/<feature>/`) are the usual fit; a frontend that owns real business rules can keep them
  in a framework-free `domain/` folder.

## Any other language

Map by analogy and state the mapping as an assumption in `DESIGN-STYLE.md`: find the module unit,
how an interface/contract is expressed, what counts as a framework import, and where the
composition root is. Say plainly that `check_style.py` cannot verify that language, and give the
manual dependency-rule checklist from the style card instead.
