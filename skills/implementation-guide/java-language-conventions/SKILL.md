---
name: java-language-conventions
description: >
  Java baseline for this catalog — version selection (detected, then confirmed once per project,
  Java 17 or newer), toolchain/build facts, a feature gate, and language-feature usage guidance
  (records, sealed interfaces, pattern matching, virtual threads, structured concurrency). Restates
  tech-stack/stacks/java-baseline.md's protocol; loaded unconditionally for every Java context by
  implementation-guide, never resolved per-topic.
---
# Java Language Conventions

Restates the protocol from `tech-stack/stacks/java-baseline.md` — read that file for the full
detection order and feature table; this file states how `implementation-guide` applies it and how
to write Java within the confirmed version. Spring Boot–specific project conventions live in
`../spring-boot-conventions/SKILL.md`.

## Version

**Project-confirmed, Java 17 or newer.** Take it from `tech-stack.md`'s `Language runtime | Java <N>`
row. If that row is missing, detect (`build.gradle` toolchain → `.java-version` / `.sdkmanrc` /
`.tool-versions` → `java -version`) and ask once, detected version first: *"Detected Java `<N>`
(`<source>`). Use Java `<N>` for this project, or pick another?"* Spring Boot 4.x requires 17+.
LTS lines are 17, 21, 25; a non-LTS choice is valid unless a confirmed NFR requires LTS — then flag
it as an Open Item, never swap silently.

## Build

- Gradle, Groovy DSL only — never Kotlin DSL, never Maven
- Explicit toolchain: `JavaLanguageVersion.of(<JAVA_VERSION>)` — the confirmed version, never a
  hardcoded number copied from an example

## Runtime

OpenJDK or a vendor build of the confirmed version (Temurin, Corretto, Zulu, Microsoft, or official
OpenJDK builds). For a non-LTS version, confirm your JDK provider actually publishes it — some
corporate distributions track LTS lines only.

## Feature gate

Never use a feature that is newer than the confirmed version. Each section below names its minimum.

| Feature | Final in Java |
|---|---|
| Records | 16 |
| Sealed classes/interfaces | 17 |
| Pattern matching for `switch`, record patterns, virtual threads, sequenced collections | 21 |
| Unnamed variables and patterns (`_`) | 22 |
| Stream gatherers | 24 |
| Flexible constructor bodies, module import declarations, scoped values | 25 |
| Structured concurrency | still preview as of 25 — check the confirmed version's release notes |

On Java 17–20, replace pattern-matching `switch` with `instanceof` pattern matching (final in 16),
and use bounded platform-thread executors instead of virtual threads.

## Preview features

Any version may ship features still flagged `--enable-preview`. These are out of scope for
production code paths in this catalog — see Structured concurrency below.

## Does NOT fit

Same disqualifiers as `java-baseline.md`: a codebase pinned below Java 17, or an LTS-required NFR
paired with a non-LTS confirmed version (flag, don't resolve here).

## Records over classes for data carriers (Java 16+)

Use a record for any immutable data holder — DTOs, value objects, command/query payloads. Compact
constructors validate; don't hand-write `equals`/`hashCode`/`toString`/accessors.

```java
// Bad — mutable class doing a record's job
public class CreateOrderRequest {
    private String customerId;
    private BigDecimal amount;
    // getters, setters, equals, hashCode, toString...
}

// Good
public record CreateOrderRequest(String customerId, BigDecimal amount) {
    public CreateOrderRequest {
        if (amount.signum() <= 0) throw new IllegalArgumentException("amount must be positive");
    }
}
```

## Sealed interfaces for closed domain hierarchies (Java 17+)

Use `sealed` when a type has a fixed, known set of implementations the compiler should enforce
exhaustiveness over (state machines, result types, domain events). Don't seal a type meant to be
extended by unknown future implementations.

```java
public sealed interface PaymentResult permits Approved, Declined, Pending {}
public record Approved(String authCode) implements PaymentResult {}
public record Declined(String reason) implements PaymentResult {}
public record Pending(String reference) implements PaymentResult {}
```

## Pattern matching for switch (Java 21+)

Prefer an exhaustive `switch` expression over `instanceof` chains once a type is sealed — the
compiler flags missing cases at the call site, not at runtime.

```java
// Bad
if (result instanceof Approved a) return ok(a.authCode());
else if (result instanceof Declined d) return error(d.reason());
else if (result instanceof Pending p) return accepted(p.reference());
else throw new IllegalStateException("unhandled");

// Good — exhaustive, no else/default needed once PaymentResult is sealed
return switch (result) {
    case Approved a -> ok(a.authCode());
    case Declined d -> error(d.reason());
    case Pending p -> accepted(p.reference());
};
```

Use guard conditions (`case Declined d when d.reason().equals("FRAUD")`) instead of nesting an `if`
inside the case body.

## Virtual threads (Java 21+)

Use virtual threads for I/O-bound concurrency (blocking HTTP/DB/file calls fanned out across many
tasks) — not for CPU-bound work, where platform threads pinned to cores still win.

```java
// Good — virtual-thread-per-task executor for blocking I/O fan-out
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    var futures = orderIds.stream()
        .map(id -> executor.submit(() -> orderClient.fetch(id)))
        .toList();
    // ...
}
```

Don't pool virtual threads (`newFixedThreadPool` defeats the point) and don't reach for them in
tight CPU-bound loops.

## Structured concurrency

Preview through at least Java 25 — check the confirmed version's release notes before treating it as final. Useful for sharing a deadline/cancellation scope across subtasks, but
don't ship it in production code paths until it finalizes. Flag any use in review as "preview API,
requires `--enable-preview`."

## Do NOT

- Do not use raw `Thread` or unbounded thread pools for I/O-bound fan-out — use virtual threads (21+), or a bounded executor below 21
- Do not hand-write `equals`/`hashCode`/`toString`/getters for immutable data — use a record
- Do not chain `instanceof` checks over a type family that could be sealed
- Do not use a feature newer than the confirmed Java version
- Do not ship preview-flagged APIs (structured concurrency, evolving Vector API) in production code
  paths
