# Design Style Skill

**Recommends a code-level design style for a requirement, lets the user choose, then applies the
chosen style to that requirement — in any programming language or framework.**

Styles covered: Domain-Driven Design (`ddd`), feature slices (`fdd`), DDD + feature slices
(`ddd-fdd`), Clean Architecture (`clean`), Hexagonal / Ports and Adapters (`hexagonal`), DDD
inside Clean or Hexagonal (`ddd+clean`, `ddd+hexagonal`), and the traditional Layered style
(`layered`, for existing codebases).

## Language- and framework-agnostic by design

The decision (signals → style) never looks at the language: a rule-heavy domain with many
integrations is `ddd+hexagonal` whether it's written in Go, Python or C#. The language only matters
when the style is **applied**: `assets/languages.md` maps the neutral terms — module, port,
framework-free core, persistence model, composition root, test runner, naming — onto Java/Kotlin,
Python, TypeScript/JavaScript, Go, C#/.NET and Rust, with a by-analogy rule for anything else. The
language and framework are detected from marker files (`pyproject.toml`, `package.json`, `go.mod`,
`*.csproj`, `build.gradle`, `Cargo.toml`, …) and confirmed with the user once.

## Why it exists

These styles are not four answers to one question. DDD is about **modeling** the business, feature
slices are about **grouping** code, and Clean and Hexagonal are about **dependency direction**.
That is why they combine, and why "which one?" is really three small decisions. This skill makes
them from evidence, names one composed style, and then turns it into a concrete layout, rule
ownership, and tests for the user's own requirement.

## Where it runs

| Mode | Trigger | Input | Output |
|---|---|---|---|
| Standalone | `/design-style`, "which design style for this", "DDD or hexagonal?" | requirement text/file, or a source dir | `DESIGN-STYLE.md` (+ code on request) |
| Pipeline | `detailed-design` **Phase 4, step 2**, once per bounded context | the context's FRs, Hard-Constraint NFRs, style ADR | language-free rows in `detailed-design.md` → `## Design Style`; bound to the confirmed language at Phase 7 |

Pipeline flow of the confirmed style:

```
architecture-decisions (deployment style)
        ▼
detailed-design  step 1 Bounded Contexts
                 step 2 Design Style  ◄── this skill, checkpoint per context
                 step 3+ Patterns, Data, API, Security (shaped by the style)
        ▼
tech-stack → prd (Design section carries the style) → implementation-guide
                                                     (resolves the style to architecture-patterns topics)
```

## How it decides

1. **Detect existing code** — `scripts/check_style.py <dir> --detect`. Existing style is
   recommended to stay; migration is only on explicit request.
2. **Extract six signals** with cited evidence: rule complexity (R), CRUD/speed (C), many features
   (F), replaceability (P), external systems/channels (X), future split/teams (S).
3. **Compose**: modeling (DDD if R or S) × dependencies (Hexagonal if X, else Clean if P) ×
   grouping (slices if C or F). Ties go to the lightest structure.
4. **Ask** the user — recommended first, with alternatives and when each would win.

## How it applies the chosen style

It loads only that style's card (`assets/styles/<style>.md`) and the target language's row of
`assets/languages.md`, and writes `DESIGN-STYLE.md` from `assets/design-style-template.md`: the
module tree in the language's idiom with the requirement's own names, a rule → owning type table
covering every business rule, dependency rules, a representative request flow, a test plan, and
recipes for adding a capability and changing a shared rule. Code is written only when asked and
must pass the checker (or the card's manual checklist for an unsupported language). For
Java/Spring Boot, each card also points to the catalog's `architecture-patterns` code reference.

## The checker

```bash
python3 scripts/check_style.py <context-src-dir> --style {layered,ddd,fdd,ddd-fdd,clean,hexagonal} \
        [--lang auto|java|kotlin|python|typescript|go|csharp] [--framework-prefix NAME]
python3 scripts/check_style.py <context-src-dir> --detect
```

Stdlib-only; parses import statements only, never compiles or runs code.

| Language | Modules identified by | Imports parsed |
|---|---|---|
| Java, Kotlin | `package` declaration (base = common prefix or `--base-package`) | `import` (type names stripped) |
| C# | `namespace` (file-scoped or block) | `using`, `using static`, aliases |
| Python | directory path under the root | `import`, `from … import` (absolute, relative, parenthesized) |
| TypeScript / JavaScript | directory path (+ file, `index` dropped) | `import … from`, side-effect `import`, `export … from`, `require()`, `import()`, `@/` `~/` aliases |
| Go | directory path | `import "…"` and import blocks, matched against `go.mod`'s module path |

The same rules apply in every language: framework-free cores (per-language framework lists,
extendable with `--framework-prefix`), inward dependency direction, feature isolation, and driving
adapters calling inbound ports rather than the service implementation. Layer names are matched
case-insensitively with common variants (`use_cases`, `controllers`, `infrastructure`, …). Test
files are skipped unless `--include-tests`. Exit 0 = clean, 1 = violations or layout mismatch,
2 = bad input. For `ddd+clean` / `ddd+hexagonal`, check with `--style clean` / `--style hexagonal`.
Rust and other languages: use the card's dependency-rule checklist.

## Files

```
design-style/
├── SKILL.md
├── README.md
├── assets/design-style-template.md
├── assets/languages.md                 language/framework detection and idiom map
├── assets/styles/{fdd,ddd,ddd-fdd,clean,hexagonal,layered}.md
└── scripts/check_style.py
```

## Pipeline Context

`brd` → `req-nfr-analysis` → `architecture-decisions` → `detailed-design` (+ `design-style`) → `tech-stack` → `prd` → `implementation-guide`

| Phase | Skill | Consumes → Produces | User checkpoint |
|---|---|---|---|
| 1 | `brd` | product concept → `BRD.md` | self-check findings flagged, never silently fixed |
| 2 | `req-nfr-analysis` | `BRD.md` → `req-nfr-analysis.md` | one batched round of open questions |
| 3 | `architecture-decisions` | FRs + Hard-Constraint NFRs → `architecture-decisions.md` (deployment style, agentic-AI fitness) | ADRs `pending` → `confirmed` |
| 4 | `detailed-design` | confirmed ADRs → `detailed-design.md` | **step 2: design style per context via `design-style`** (language-free) |
| 5 | `tech-stack` | `detailed-design.md` → `tech-stack.md` | Java version once per project; batch + individual row confirmation |
| 6 | `prd` | all five files → `PRD.md` | none — assembly only; unresolved items go to Open Items |
| 7 | `implementation-guide` | `PRD.md` + `tech-stack.md` → `CLAUDE.md` / `AGENTS.md` | none — resolves citations and binds the design style to each context's language |

**This skill** runs inside Phase 4 as `detailed-design` step 2 (one language-free decision per bounded context), and standalone on any requirement. Phase 7 writes the confirmed style in each context's language.

Each phase reads only confirmed upstream output and never re-decides it; anything still `pending` blocks the step that needs it and is routed back. Utilities (`poc`, `teach-me`, `tutorial-author`, `arch-diagram-generator`) and the reference skills (`architecture-patterns`, `rest-api`, `persistence`, …, `frontend`) sit outside the pipeline.


## Related skills

- `architecture-decisions` — deployment style (monolith / microservices); an input signal (S) here.
- `detailed-design` — calls this skill at step 2.
- `architecture-patterns` — Java/Spring Boot code reference per style: `domain-driven-design`,
  `vertical-slice`, `clean-architecture`, `hexagonal-architecture`, `layered-architecture`.
- `implementation-guide` — resolves the confirmed style to those topics in `CLAUDE.md`/`AGENTS.md`.

## Installation

```bash
./install.sh --skill design-style --target claude
```
