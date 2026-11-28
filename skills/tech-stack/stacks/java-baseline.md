# Java Version Selection

Applies to every Spring Boot 4.x playbook in this catalog and to every other skill that writes or
explains Java. The Java version is **not** a house default — it is asked once per project, with the
detected version offered first. Every Spring Boot playbook inherits the confirmed answer.

This file is the canonical protocol. Skills that can be installed on their own carry a short inline
copy of the rule and point here for the feature table.

## Floor

**Java 17 or newer.** Spring Boot 4.x requires Java 17+. A codebase pinned below 17 disqualifies
Spring Boot 4.x entirely — flag it, don't work around it.

## Detect, then confirm (ask once per project)

1. **Detect** — first hit wins:
   1. `build.gradle` → `java { toolchain { languageVersion = JavaLanguageVersion.of(N) } }`
   2. `.java-version`, `.sdkmanrc` (`java=`), or `.tool-versions` (`java`)
   3. `java -version` on the current `PATH`
   4. Installed JDKs, offered as alternatives (macOS: `/usr/libexec/java_home -V`; elsewhere
      `sdk list java --installed` or the JDK directory listing)
2. **Confirm** — one question, the detected version as the first option, then the other installed
   JDKs and the LTS lines not already listed (17, 21, 25):
   *"Detected Java `<N>` (`<source>`). Use Java `<N>` for this project, or pick another?"*
   If nothing is detected, ask the same question without a pre-filled default.
3. **Record** — once answered, never ask again in the same project:
   - pipeline: a `Language runtime | Java <N>` row in `tech-stack.md`, `status: confirmed`,
     source `user-confirmed (detected <N> from <source>)`;
   - a skill used directly: state the version in its output (spec, lesson, tutorial, or code
     comment in the build file) and reuse it for the rest of the session.

## LTS check

LTS lines are 17, 21, and 25. A non-LTS choice (e.g. 27) is valid. If a confirmed NFR requires an
LTS runtime and the chosen version is non-LTS, raise it as an Open Item — never silently swap the
version, and never silently ignore the NFR.

## Build

- Gradle, Groovy DSL only — never Kotlin DSL (`build.gradle`, not `build.gradle.kts`)
- Explicit toolchain with the confirmed version: `JavaLanguageVersion.of(<JAVA_VERSION>)`
- Confirm the JDK vendor publishes builds for the chosen version — some corporate distributions
  track LTS lines only

## Feature gate

Never use a language or library feature that is newer than the confirmed version. Preview features
(`--enable-preview`) stay out of production code paths on any version.

| Feature | Final in Java |
|---|---|
| Records | 16 |
| Sealed classes/interfaces | 17 |
| Pattern matching for `switch`, record patterns | 21 |
| Virtual threads | 21 |
| Sequenced collections (`getFirst()`, `reversed()`) | 21 |
| Markdown documentation comments (`///`) | 23 |
| Unnamed variables and patterns (`_`) | 22 |
| Stream gatherers (`Stream.gather`) | 24 |
| Flexible constructor bodies (statements before `super(...)`) | 25 |
| Module import declarations (`import module java.base;`) | 25 |
| Scoped values (`ScopedValue`) | 25 |
| Structured concurrency (`StructuredTaskScope`) | still preview as of 25 — check the chosen version's release notes before use |

For anything not in this table, check the JEP's "Release" field against the confirmed version
before using it — never assume.

## Implementation detail

Feature-by-feature usage guidance lives in `implementation-guide` (Phase 7) —
`java-language-conventions/SKILL.md`, `spring-boot-conventions/SKILL.md`. This file states the
protocol; those state how to write code within the confirmed version.
