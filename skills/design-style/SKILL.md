---
name: design-style
description: Language- and framework-agnostic. Recommends a code design style for a requirement or bounded context — Domain-Driven Design, feature slices (FDD), DDD + feature slices, Clean Architecture, Hexagonal (ports and adapters), or Layered — from cited evidence, asks the user to pick, then applies the chosen style to that requirement in the project's own language and framework (Java/Kotlin, Python, TypeScript/JavaScript, Go, C#, Rust, or any other by analogy) as a DESIGN-STYLE.md (module tree with the requirement's own names, which type owns each business rule, dependency rules, tests, recipes), writing code only on request and verifying it with a multi-language import-direction checker. Use when asked "which design style / DDD or hexagonal / clean architecture / vertical slices for this", or to structure a new service. Runs standalone, and inside detailed-design (Phase 4, step 2) per bounded context. Not for deployment style (monolith vs microservices) — that is architecture-decisions.
license: Apache-2.0
compatibility: Claude Code, OpenAI Codex, Google Antigravity 2
argument-hint: "<requirement text, a path to it, or a source directory to restructure>"
metadata:
  tier_policy: "reasoning tier for signal extraction, recommendation, and the rule-to-type mapping; lightweight tier for language/style detection, the checker run, and template formatting"
---
# Design Style Skill

Input: $ARGUMENTS

## Directives

1. **The style is decided language-free; the language only shapes how it is written.** Signals,
   recommendation and choice never depend on the language. The language and framework are applied
   only in the Apply step, through `assets/languages.md`.
2. **Three axes, one named style.** The styles answer different questions: *modeling* (rich domain
   model or not — DDD), *grouping* (layers/rings vs feature slices — FDD), *dependencies* (none,
   Clean rings, or Hexagonal ports). Decide each axis from evidence, then name one composed style:
   `fdd`, `ddd`, `ddd-fdd`, `clean`, `hexagonal`, `ddd+clean`, `ddd+hexagonal`, or `layered`.
   Never both Clean and Hexagonal in one application — they solve the same problem.
3. **Existing code wins.** If source exists, run `python3 scripts/check_style.py <dir> --detect`
   (any supported language) or read the module names. Recommend keeping the detected style;
   restructuring is a separate, explicitly requested migration — never a side effect.
4. **Evidence, not taste.** Every signal cites its trigger in ≤10 words (requirement sentence, FR
   ID, NFR row, ADR). No evidence → "not evidenced".
5. **Lightest structure that fits.** Ties go to less structure. No Clean or Hexagonal without a
   replaceability/integration signal; no DDD without a rule-complexity signal.
6. **The user decides.** Ask once: *"Recommended: `<style>` — `<one-line why>`. Use it, or pick
   another: `<alt 1>`, `<alt 2>`, …?"* — recommended first, at most 4 options, plus free text. A
   choice against the recommendation is honoured and recorded as `user-selected over
   recommendation` — never argued twice.
7. **Language and framework: detect, then confirm once** (standalone mode, before Apply). Detect
   from marker files (`build.gradle`/`pom.xml`, `pyproject.toml`, `package.json`+`tsconfig.json`,
   `go.mod`, `*.csproj`, `Cargo.toml`, …) and the requirement text, per `assets/languages.md`. Ask:
   *"Detected `<language>` `<version>` with `<framework>` (`<source>`). Design for it, or another
   language/framework?"* Nothing detected and none named → ask, offering "language-neutral" as an
   option. If the language is **Java**, also apply the catalog's Java version rule: use the confirmed
   version, else ask *"Detected Java `<N>` (`<source>`). Use Java `<N>`, or pick another?"* (floor 17
   for Spring Boot 4; never use a feature newer than it — `tech-stack/stacks/java-baseline.md`).
8. **Apply in the target language's idiom, with the requirement's own names.** The style card
   supplies the shape; `assets/languages.md` supplies the module unit, how a port is expressed,
   what counts as a framework import, naming conventions and the test runner; the requirement
   supplies every name. Never leave example names (`Order`, `placeorder`) unless the requirement is
   about orders. Every business rule in the requirement appears in the rule → owner table.
9. **Code only on request.** Default output is the design doc. When asked to implement: follow the
   card and the language row (and, for Java/Spring Boot, the card's `architecture-patterns` topic),
   then run `check_style.py --style <style>` and fix every finding. For a language the checker
   doesn't support, walk the card's dependency-rule checklist by hand and say so.
10. **"FDD" means feature slices**, not Feature-Driven Development (the Coad Agile process). If the
    user clearly means the process, say it is out of scope.
11. **Context** — load only the chosen style's card and only the target language's row of
    `assets/languages.md`, and only after the user picks.

## Selection rubric (language-independent)

| Signal | Evidence looks like | Pushes toward |
|---|---|---|
| R — rule complexity / change rate | invariants, state machines, calculations, "rules change often" | DDD model |
| C — CRUD / dashboard / speed | forms, lists, admin screens, small team, tight deadline | `fdd` |
| F — many features to find and change | ≥5 distinct use cases | slices (`ddd-fdd` if R too) |
| P — replaceability / framework-free tests | framework, database or delivery must be swappable; Maintainability & Portability hard constraint | `clean` |
| X — many external systems or driving channels | database + broker + email + third-party API; HTTP + queue + CLI | `hexagonal` |
| S — future split / several teams | microservices ADR, team boundaries, "may split later" | DDD bounded contexts, each `ddd+clean` or `ddd+hexagonal` |

Composition:
- **Modeling:** DDD if R or S; otherwise none.
- **Dependencies:** Hexagonal if X; else Clean if P; else none. (Both → Hexagonal plus a note.)
- **Grouping:** slices if C or F and no dependency style chosen; otherwise the dependency style's layout.

| Modeling | Dependencies | Grouping | Style |
|---|---|---|---|
| none | none | slices | `fdd` |
| DDD | none | layers | `ddd` |
| DDD | none | slices | `ddd-fdd` |
| none / DDD | Clean | rings | `clean` / `ddd+clean` |
| none / DDD | Hexagonal | ports | `hexagonal` / `ddd+hexagonal` |
| none | none | layers (existing code only) | `layered` |

UI-only frontends: DDD and Hexagonal rarely pay off; recommend `fdd` (feature folders) unless the
frontend itself owns real business rules (see `assets/languages.md`, Frontend apps).

## Modes

- **Standalone** — input is a requirement (text or file) or a source directory. Output:
  `DESIGN-STYLE.md` in the current directory (ask before overwriting), plus code only if requested.
- **Pipeline** — called by `detailed-design` step 2, once per bounded context, with that context's
  FRs, Hard-Constraint NFRs, and the confirmed style ADR. The language is **not** known yet (that's
  `tech-stack`, Phase 5), so skip directive 7 and output only the language-free decision: one row
  per context for `detailed-design.md` → `## Design Style` (Context | Style | Why | Alternatives |
  Status). No file, no code. `implementation-guide` (Phase 7) later binds the confirmed style to
  the context's confirmed language using `assets/languages.md`.

## Process

1. **Detect** *(lightweight)* — existing source? run `--detect`; record style and language.
2. **Extract signals** *(reasoning)* — table: Signal | Evidence (≤10 words) | Present? for R, C, F, P, X, S.
3. **Recommend** *(reasoning)* — compose per the rubric. Table: Recommended | Why (signals) |
   Cost / main risk | Alternatives (2, each with "wins if…").
4. **Ask** — per directive 6. Stop until answered. (Pipeline mode ends here.)
5. **Language** — per directive 7.
6. **Apply** *(reasoning)* — load `assets/styles/<style>.md` (for `ddd+clean` / `ddd+hexagonal`,
   load `clean.md` / `hexagonal.md` and fill the core with DDD building blocks) and the language's
   row in `assets/languages.md`. Fill `assets/design-style-template.md`.
7. **Implement** *(only if requested)* — per directive 9.
8. **Self-check** *(mandatory)* — every requirement rule has an owner; every module in the tree
   obeys the card's dependency rule; names follow the requirement and the language's naming
   convention; alternatives are stated; if code was written, `check_style.py` exits 0 (or the
   manual checklist is complete for an unsupported language).
9. **Report** — ≤5 lines: chosen style (and whether it was the recommendation), language/framework,
   file path, rule count, checker result if code was written.

## Output: `DESIGN-STYLE.md`

Decision (signals, recommendation, user's choice, language/framework) · Module Layout · Rule
Ownership (rule → type → why there) · Dependency Rules · Request Flow (one use case) · Test Plan ·
Recipes (add a capability, change a shared rule) · Verification · Alternatives Considered.

## Checker

`python3 scripts/check_style.py <context-src-dir> --style <style> [--lang auto|java|kotlin|python|typescript|go|csharp]`
— or `--detect`. Parses imports only; module segments identify layers in every language. For
`ddd+clean` / `ddd+hexagonal`, check with `--style clean` / `--style hexagonal`. Add project-specific
framework packages with `--framework-prefix <name>` (repeatable).

## Out of Scope

- Deployment/architecture style (monolith, microservices, event-driven) — `architecture-decisions`.
- Technology choice — `tech-stack`. Component patterns (CQRS, saga) — `detailed-design` step 3.
- Restructuring an existing codebase unless explicitly asked.
