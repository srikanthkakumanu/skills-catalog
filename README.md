# Agent Skills Catalog (`skills-catalog`)

[![Standard](<https://img.shields.io/badge/Standard-Agent%20Skills%20Spec-blue.svg>)](registry.json)
[![Runtimes](<https://img.shields.io/badge/Runtimes-Antigravity%20%7C%20Claude%20%7C%20Codex-purple.svg>)](#-runtime-compatibility-matrix)
[![Cost Optimization](<https://img.shields.io/badge/Model%20Routing-Cost%20Tiered-brightgreen.svg>)](#-model-selection--cost-optimization-framework)
[![Context Management](<https://img.shields.io/badge/Context%20Window-Optimized%20Budget-orange.svg>)](#-context-window-management--token-efficiency-standard)
[![License](<https://img.shields.io/badge/License-Apache%202.0-green.svg>)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-Passing-brightgreen.svg)](#-testing--quality-assurance)

A curated, production-grade monorepo of modular **Agent Skills** engineered for cross-runtime execution across **Google Antigravity 2.x**, **Claude Code**, and **OpenAI Codex**, complying with the open **Agent Skills Standard**.

---

## 📑 Table of Contents

- [Overview &amp; Architecture](#-overview--architecture)
- [Runtime Compatibility Matrix](#-runtime-compatibility-matrix)
- [Available Skills](#-available-skills)
- [⚡ Model Selection &amp; Cost Optimization Framework](#-model-selection--cost-optimization-framework)
- [🧠 Context Window Management &amp; Token Efficiency Standard](#-context-window-management--token-efficiency-standard)
- [Installation &amp; Deployment](#-installation--deployment)
- [Agent Skills Standard Specification](#-agent-skills-standard-specification)
- [Central Registry (`registry.json`)](#-central-registry-registryjson)
- [Testing &amp; Quality Assurance](#-testing--quality-assurance)
- [Authoring &amp; Contributing Skills](#-authoring--contributing-skills)
- [License](#-license)

---

## 🧭 Overview & Architecture

The **Agent Skills Catalog** provides a standardized, runtime-agnostic collection of domain-expert AI agent skills. Each skill encapsulates autonomous cognitive workflows, prime directives, output schemas, validation linters, model tier routing, and verification test suites.

### Monorepo Structure

```text
skills-catalog/
├── registry.json                    # Central catalog manifest & machine-readable registry
├── install.sh                       # Multi-runtime CLI installer (symlink / copy modes)
├── README.md                        # Catalog-wide overview and documentation (this file)
├── pyproject.toml                   # Python >= 3.9, dev tools (pytest, ruff) — run via uv
├── session-notes/                   # Historical design notes (superseded; kept for the record)
├── skills/                          # Modular agent skills directory
│   ├── <skill_name>/                # Workflow / utility skill package
│   │   ├── SKILL.md                 # Frontmatter + directives + process + output contract
│   │   ├── README.md                # Reference manual for the skill
│   │   ├── assets/                  # Templates, style cards, reference tables (loaded on demand)
│   │   └── scripts/                 # Stdlib-only validators and helpers
│   └── <category>/                  # Reference skill (rest-api, persistence, …, frontend)
│       ├── SKILL.md, README.md      # Router: topic table + "Java Version" rule
│       └── <topic>/                 # SKILL.md + examples/ (bad vs good) + templates/ + agents/openai.yaml
└── tests/                           # Catalog-wide automated test suite
    ├── test_registry.py             # Manifest fields, paths, and metadata
    ├── test_consistency.py          # Cross-references: names, paths, directives, Java rule, style topics
    ├── test_check_style.py          # design-style checker, every style × every language
    ├── test_validate_tutorial.py    # tutorial-author validator
    └── test_validate_teach_me.py    # teach-me validator and PDF helper
```

### Pipeline at a Glance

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

Each phase reads only confirmed upstream output and never re-decides it; anything still `pending` blocks the step that needs it and is routed back. Utilities (`poc`, `teach-me`, `tutorial-author`, `arch-diagram-generator`) and the reference skills (`architecture-patterns`, `rest-api`, `persistence`, …, `frontend`) sit outside the pipeline.


---

## 🚀 Runtime Compatibility Matrix

All skills in this catalog are designed for zero-friction cross-runtime compatibility:

| Runtime Environment              | Target Installation Path                                          | Discovery & Trigger Mechanism                                   | Status                              |
| :------------------------------- | :---------------------------------------------------------------- | :-------------------------------------------------------------- | :---------------------------------- |
| **Google Antigravity 2.x** | `~/.antigravity/skills/<skill>/` or `.agents/skills/<skill>/` | Slash commands (`/<skill>`), Natural Language, Auto-Discovery | **Tier 1 Supported**          |
| **Claude Code**            | `~/.claude/skills/<skill>/`                                     | Slash commands (`/<skill>`), Prompt Invocation                | **Tier 1 Supported**          |
| **OpenAI Codex**           | `~/.codex/skills/<skill>/`                                      | Slash commands (`/<skill>`), Prompt Invocation                | **Tier 1 Supported**          |
| **Standalone / CI**        | Native CLI (`python3`)                                          | Direct script execution, GitHub Actions / CI runners            | **Supported (Python >= 3.9)** |

---

## 📚 Available Skills

Each skill in the catalog is self-contained and documented with its own dedicated `README.md`:

| Skill                                                                                                                                                                                                                      | Version   | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Target Runtimes            | Cost & Context Profile                      | Dedicated Documentation                                                                                                                         |
| :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------- | :------------------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------------- |
| [`brd`](skills/brd/)                                                                                                                                                      | `1.0.0` | Produces a compact Business Requirements Document — domain, personas, use cases with happy/negative paths and acceptance criteria, scope boundaries, and self-checks for framing claims, contradictions, and orphaned scope items. Pure functional scope: WHAT and WHO, never HOW.                                                                                                                                                                                                                               | Antigravity, Claude, Codex | Lightweight Single-Pass                     | [**`skills/brd/README.md`**](skills/brd/README.md)                                       |
| [`req-nfr-analysis`](skills/req-nfr-analysis/)                                                                                                                            | `1.0.0` | Normalizes a BRD's functional requirements and tags NFRs across 10 categories (Performance & Scalability, Reliability & Recovery, Security, Compliance & Data Governance, Usability & Accessibility, Maintainability & Portability, Observability, Transparency/Explainability, Cost, Other), flags contradictions and unsupported claims, prioritizes as hard-constraint or nice-to-have.                                                                                                                        | Antigravity, Claude, Codex | Lightweight Single-Pass                     | [**`skills/req-nfr-analysis/README.md`**](skills/req-nfr-analysis/README.md)             |
| [`architecture-decisions`](skills/architecture-decisions/)                                                                                                                | `1.0.0` | Decides architecture style and agentic-AI fitness from normalized requirements, produces compact ADRs (Decision / Why / Alternatives / Status), gated behind mandatory confirmation checkpoint. "Not applicable" is valid when no agentic capability is evidenced.                                                                                                                                                                                                                                                                                  | Antigravity, Claude, Codex | Lightweight Single-Pass + Checkpoint Gate   | [**`skills/architecture-decisions/README.md`**](skills/architecture-decisions/README.md) |
| [`detailed-design`](skills/detailed-design/)                                                                                                                              | `1.0.0` | Turns confirmed architecture decisions into bounded contexts, design pattern selection, data architecture, API contracts, and security model. Traces every hard-constraint NFR to a design decision or flags it unaddressed. Refuses to run against unconfirmed ADRs.                                                                                                                                                                                                                                             | Antigravity, Claude, Codex | Lightweight Single-Pass + Checkpoint Guard  | [**`skills/detailed-design/README.md`**](skills/detailed-design/README.md)               |
| [`design-style`](skills/design-style/) | `1.0.0` | Language- and framework-agnostic. Recommends a code design style per bounded context — DDD, feature slices, DDD + slices, Clean Architecture, Hexagonal, or Layered — from cited evidence, asks you to choose, then applies it in your language and framework as `DESIGN-STYLE.md` (module tree, rule ownership, dependency rules, tests), with code on request checked by an import-direction validator (Java, Kotlin, Python, TypeScript/JS, Go, C#). Runs **inside `detailed-design` (Phase 4, step 2)** and standalone. | Antigravity, Claude, Codex | Lightweight Single-Pass + Checkpoint Gate | [**`skills/design-style/README.md`**](skills/design-style/README.md) |
| [`tech-stack`](skills/tech-stack/)                                                                                                                                        | `1.0.0` | Selects full-stack technology choices per bounded context from detailed design, citing catalog playbooks where they fit or presenting tradeoff options with a mandatory confirmation checkpoint. Never decides off-catalog stacks unilaterally.                                                                                                                                                                                                                                                                   | Antigravity, Claude, Codex | Lightweight Single-Pass + Playbook-First    | [**`skills/tech-stack/README.md`**](skills/tech-stack/README.md)                         |
| [`prd`](skills/prd/)                                                                                                                                                      | `1.0.0` | Assembles a Product Requirements Document by pulling confirmed sections from all five upstream documents per a section manifest. No new judgments — pure assembly only. Aggregates all unresolved items (pending, open questions, structural findings) into one Open Items section.                                                                                                                                                                                                                              | Antigravity, Claude, Codex | Lightweight Single-Pass + Assembly          | [**`skills/prd/README.md`**](skills/prd/README.md)                                       |
| **Stack-Specific Extension** — Runs after `PRD.md`, conditional on `tech-stack`'s selection (Spring Boot 4.x / Java 17+, Python 3.11.x AI-agentic, or evidence-gated Next.js/React/TypeScript frontend contexts) |           |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |                            |                                             |                                                                                                                                                 |
| [`implementation-guide`](skills/implementation-guide/)                                                                                                                    | `1.0.0` | Resolves confirmed`tech-stack.md` playbook citations against this catalog's migrated Spring Boot 4.x / Java 17+ reference guides and produces project conventions (`CLAUDE.md`/`AGENTS.md`). Makes no architecture, stack, or requirement decisions — not part of the six-phase decision pipeline below, and not read by any phase in it.                                                                                                                                                                   | Antigravity, Claude, Codex | Lightweight Lookup + Resolution             | [**`skills/implementation-guide/README.md`**](skills/implementation-guide/README.md)     |
| **Isolated Skills** — Optional, standalone utilities that support the pipeline                                                                                                                                      |           |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |                            |                                             |                                                                                                                                                 |
| [`arch-diagram-generator`](skills/arch-diagram-generator/)                                                                                                                | `1.0.0` | Transforms natural language system descriptions into polished, presentation-ready architecture diagrams suitable for solution design, technical presentations, and executive reviews. Supports layered architecture, agentic AI systems, business workflows, and enterprise-grade visual styling.                                                                                                                                                                                                                 | Antigravity, Claude, Codex | Lightweight Single-Pass + Visual Generation | [**`skills/arch-diagram-generator/README.md`**](skills/arch-diagram-generator/README.md) |
| [`tutorial-author`](skills/tutorial-author/)                                                                                                                              | `1.0.0` | Authors a hands-on`TUTORIAL.md` (default `docs/`): plain-language concept intro, optional architecture diagram via `arch-diagram-generator`, full table of contents, back-to-top anchors, and verified step-by-step implementation instructions stating where and how to make each code/config change, plus troubleshooting and next steps. Ships a structural validator.                                                                                                                                   | Antigravity, Claude, Codex | Lightweight Single-Pass + Self-Check        | [**`skills/tutorial-author/README.md`**](skills/tutorial-author/README.md)               |
| [`teach-me`](skills/teach-me/)                                                                                                                                            | `1.0.0` | Teaches any topic in simple English as one ordered lesson: researches the topic, proposes an outline of topics and sub-topics, asks which related topics to include and whether to write HTML, PDF, or Markdown, then explains step by step with easy code and configuration examples, files to create or modify, best practices in context, Note/Warning/Help callouts, a nested table of contents, and back-to-top links. Ships HTML and Markdown templates, a structural validator, and an HTML-to-PDF helper. | Antigravity, Claude, Codex | Lightweight Single-Pass + Self-Check        | [**`skills/teach-me/README.md`**](skills/teach-me/README.md)                             |
| [`poc`](skills/poc/)                                                                                                                                                      | `1.0.0` | Turns a business requirement into one concise, implementation-ready `SPEC.md` for a time-boxed proof of concept (~75 min end to end, ~35 min coding): assumptions, tech stack, rules, data contract with verified expected outputs, core logic, FR/NFR tables, edge-case and gap decisions, testable acceptance criteria, unit test cases including edge cases, implementation order, and ready-to-paste test-generation and code-generation prompts. Spec only, never code.                                     | Antigravity, Claude, Codex | Lightweight Single-Pass + Self-Check        | [**`skills/poc/README.md`**](skills/poc/README.md)                                       |
| **Spring Boot 4.x Reference Skills** — Directly triggerable Spring Boot 4.x / Java 17+ topic collections; also resolved by `implementation-guide` once `tech-stack` confirms a matching context                  |           |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |                            |                                             |                                                                                                                                                 |
| [`rest-api`](skills/rest-api/)                                                                                                                                            | `1.0.0` | REST controller conventions, API versioning, HATEOAS, OpenAPI-first generation, RFC 9457 error responses, and declarative HTTP interface clients (6 topics).                                                                                                                                                                                                                                                                                                                                                      | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/rest-api/README.md`**](skills/rest-api/README.md)                             |
| [`persistence`](skills/persistence/)                                                                                                                                      | `1.0.0` | Spring Data JPA/Hibernate 7 entities, Spring Data Redis caching, Flyway migrations, transactional patterns, and JSpecify null-safety (5 topics).                                                                                                                                                                                                                                                                                                                                                                  | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/persistence/README.md`**](skills/persistence/README.md)                       |
| [`security`](skills/security/)                                                                                                                                            | `1.0.0` | First-party JWT authentication and OAuth2 resource-server validation with Spring Security 7 (2 topics).                                                                                                                                                                                                                                                                                                                                                                                                           | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/security/README.md`**](skills/security/README.md)                             |
| [`architecture-patterns`](skills/architecture-patterns/)                                                                                                                  | `1.0.0` | Domain-driven design, hexagonal architecture, Clean Architecture, vertical (feature) slices, layered architecture, multi-tenancy, and Spring Modulith (7 topics) — the code reference for the style `design-style` selects.                                                                                                                                                                                                                                                                                                                                                                                                | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/architecture-patterns/README.md`**](skills/architecture-patterns/README.md)   |
| [`messaging`](skills/messaging/)                                                                                                                                          | `1.0.0` | Kafka/RabbitMQ/Pulsar/JMS event-driven messaging and Spring Cloud Gateway 5 edge routing (2 topics).                                                                                                                                                                                                                                                                                                                                                                                                              | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/messaging/README.md`**](skills/messaging/README.md)                           |
| [`testing`](skills/testing/)                                                                                                                                              | `1.0.0` | Unit, slice, and integration test structure and tooling — Mockito,`@WebMvcTest`, `@DataJpaTest`, Testcontainers (1 topic).                                                                                                                                                                                                                                                                                                                                                                                   | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/testing/README.md`**](skills/testing/README.md)                               |
| [`observability`](skills/observability/)                                                                                                                                  | `1.0.0` | Actuator/Micrometer/OpenTelemetry production observability and Spring AI-specific model observability (2 topics).                                                                                                                                                                                                                                                                                                                                                                                                 | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/observability/README.md`**](skills/observability/README.md)                   |
| [`batch`](skills/batch/)                                                                                                                                                  | `1.0.0` | Spring Batch 6 chunk-oriented jobs, restartability, and fault-tolerant ETL pipelines (1 topic).                                                                                                                                                                                                                                                                                                                                                                                                                   | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/batch/README.md`**](skills/batch/README.md)                                   |
| [`ai-integration`](skills/ai-integration/)                                                                                                                                | `1.0.0` | Spring AI 2.0 ChatClient/RAG/embeddings integration and exposing app capabilities as MCP tools (2 topics).                                                                                                                                                                                                                                                                                                                                                                                                        | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/ai-integration/README.md`**](skills/ai-integration/README.md)                 |
| [`resilience`](skills/resilience/)                                                                                                                                        | `1.0.0` | Native`@Retryable`/`@ConcurrencyLimit` resilience and database-backed idempotency patterns (2 topics).                                                                                                                                                                                                                                                                                                                                                                                                        | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/resilience/README.md`**](skills/resilience/README.md)                         |
| [`configuration`](skills/configuration/)                                                                                                                                  | `1.0.0` | Grouped, typed`@ConfigurationProperties` binding, validation, profiles, and secrets (1 topic).                                                                                                                                                                                                                                                                                                                                                                                                                  | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/configuration/README.md`**](skills/configuration/README.md)                   |
| [`deployment`](skills/deployment/)                                                                                                                                        | `1.0.0` | Container-native deployment: OCI images, buildpacks, AOT, and GraalVM native executables (1 topic).                                                                                                                                                                                                                                                                                                                                                                                                               | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/deployment/README.md`**](skills/deployment/README.md)                         |
| [`reactive`](skills/reactive/)                                                                                                                                            | `1.0.0` | Fully-reactive request paths: WebFlux, Reactor, R2DBC, streaming, and backpressure (1 topic).                                                                                                                                                                                                                                                                                                                                                                                                                     | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/reactive/README.md`**](skills/reactive/README.md)                             |
| **Frontend Reference Skills** — Directly triggerable Next.js/React/TypeScript topic collection; also resolved by `implementation-guide` once `tech-stack` confirms an evidence-gated frontend context           |           |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |                            |                                             |                                                                                                                                                 |
| [`frontend`](skills/frontend/)                                                                                                                                          | `1.0.0` | Next.js 16 App Router, React 19 component patterns, TanStack Query data fetching, React Hook Form + Zod validation, Tailwind CSS styling, Vitest/RTL/Playwright testing, and performance/accessibility (8 topics).                                                                                                                                                                                                                                                                                                | Antigravity, Claude, Codex | Lightweight Reference Lookup                | [**`skills/frontend/README.md`**](skills/frontend/README.md)                             |

*(Additional skills can be authored and added following the [Contribution Guide](#-authoring--contributing-skills).)*

---

## ⚡ Design Principles: Lightweight Single-Pass & Assembly-Based Workflows

The six-phase pipeline prioritizes **focused decision-making** over heavyweight multi-phase reasoning. Each skill is designed as a **single-pass, lightweight process** that:

1. **Consumes upstream outputs** — Takes confirmed decisions from prior phases as input
2. **Produces focused output** — Delivers one specific artifact per skill
3. **Enforces checkpoints** — Uses mandatory confirmation gates for pending decisions
4. **Avoids redundant reasoning** — Each phase builds on prior work, never re-decides
5. **Stays in scope** — Executes only the directives it's responsible for

### Cost & Context Efficiency

- **No multi-scope complexity** — Each skill is a single, focused workflow (not minimal/prototype/mvp/full variants)
- **No model tiering** — Skills are designed to be efficient regardless of model tier
- **Single-pass execution** — No re-derivation loops or costly re-reasoning cycles
- **Assembly-based thinking** — Phases 1-5 make decisions; Phase 6 assembles them (no new judgments)

This approach minimizes cognitive load on both AI and human stakeholders, reducing decision fatigue and token expenditure.

### Java Version — Asked, Never Assumed

No skill hardcodes a Java version. Every Java-using skill (`tech-stack`, `implementation-guide`, `design-style`, the 13 Spring Boot reference skills, `poc`, `teach-me`, `tutorial-author`) detects the version — `build.gradle` toolchain → `.java-version` / `.sdkmanrc` / `.tool-versions` → `java -version` — and asks once per project with the detected version offered first. Floor is Java 17 (Spring Boot 4). The pipeline records the answer as a confirmed `Language runtime` row in `tech-stack.md`; features newer than the confirmed version are never used. Protocol and feature gate: [`skills/tech-stack/stacks/java-baseline.md`](skills/tech-stack/stacks/java-baseline.md).

---

## 🧠 Context Window Management & Token Efficiency Standard

Each skill is designed to minimize context overhead:

- **Compact SKILL.md** — Directives fit on one screen; references are links, not inlined
- **Clear input/output** — Each skill knows exactly what it consumes and produces
- **No re-reading** — Upstream decisions are trusted; confirmed items are never re-analyzed
- **No optional states** — No scope variants or model-dependent branches; one workflow per skill
- **Checkpoint gates** — Pending decisions stop execution, preventing speculative processing

This results in predictable, low-overhead execution: read upstream output once, apply directives, produce output, move to next phase.

---

## 📦 Installation & Deployment

Deploy skills from this catalog to your local AI agent runtimes using the automated installer script [`install.sh`](install.sh).

### Quick Start

```bash
# Install all skills to all supported runtimes (symlinks)
./install.sh

# Install all skills via file copy (recommended if symlinks don't work)
./install.sh --mode copy

# Force-reinstall all skills (overwrites existing installations)
./install.sh --force
```

### Targeted Installations

```bash
# Install all skills to a specific runtime
./install.sh --target claude          # Claude Code only
./install.sh --target antigravity     # Google Antigravity only
./install.sh --target codex           # OpenAI Codex only

# Install a single skill (e.g., 'brd') to all runtimes
./install.sh --skill brd

# Install a single skill to a specific runtime
./install.sh --skill brd --target claude

# Install the time-boxed POC spec skill for Claude Code
./install.sh --skill poc --target claude

# Force-reinstall a specific skill (overwrites)
./install.sh --skill brd --force

# Install via file copy to a specific runtime
./install.sh --skill detailed-design --target claude --mode copy
```

### Common Installation Scenarios

| Scenario                                        | Command                                 |
| :---------------------------------------------- | :-------------------------------------- |
| First-time setup (all skills, all runtimes)     | `./install.sh --mode copy`            |
| Update a single skill after edits               | `./install.sh --skill <name> --force` |
| Reinstall everything from scratch               | `./install.sh --force --mode copy`    |
| Install only for Claude Code                    | `./install.sh --target claude`        |
| Troubleshoot: use copy mode instead of symlinks | `./install.sh --mode copy --force`    |

### CLI Installer Options Reference

| Flag                 | Argument                                              | Description                                | Default     |
| :------------------- | :---------------------------------------------------- | :----------------------------------------- | :---------- |
| `-t`, `--target` | `antigravity` \| `claude` \| `codex` \| `all` | Target runtime environment                 | `all`     |
| `-m`, `--mode`   | `symlink` \| `copy`                               | Installation method (symlink or file copy) | `symlink` |
| `-s`, `--skill`  | `<skill_name>` \| `all`                           | Specific skill to deploy or`all`         | `all`     |
| `-f`, `--force`  | (None)                                                | Force-overwrite existing installations     | `false`   |
| `-h`, `--help`   | (None)                                                | Display full help and usage details        |             |

### Installation Locations

Skills are installed to these standard locations:

- **Claude Code**: `~/.claude/skills/<skill_name>/`
- **Google Antigravity**: `~/.antigravity/skills/<skill_name>/` or `.agents/skills/<skill_name>/`
- **OpenAI Codex**: `~/.codex/skills/<skill_name>/`

---

## 📐 Agent Skills Standard Specification

Each skill in `skills/<skill_name>/` follows the standardized Agent Skills anatomy:

1. **`SKILL.md` (Required Entrypoint)**:
   - Contains YAML frontmatter metadata (`name`, `description`, `license`, `compatibility`).
   - Defines agent persona, behavioral boundaries, and prime directives.
   - Skills are intentionally simplified: one workflow per skill, no scopes/models/context_optimization variants.
2. **`README.md` (Required Documentation)**:
   - Complete reference manual for the specific skill, explaining role, input/output, process steps, and when to use it.
3. **`assets/` (Optional Resources)**:
   - Houses templates, schemas, reference examples, and architectural diagrams (loaded on-demand by skills).
4. **`scripts/` (Optional Tooling)**:
   - Standalone utilities and validators (e.g., zero-dependency Python scripts).

### Standard YAML Frontmatter Example (Simplified)

```yaml
---
name: sample-skill
description: What the skill does and when to trigger it.
license: Apache-2.0
compatibility: Claude Code, OpenAI Codex, Google Antigravity 2
---
```

**Note:** The current catalog skills use this simplified frontmatter. Optional extensions like `models`, `scopes`, or `context_optimization` can be added to individual skills when needed, but are not required.

---

## 🗂️ Central Registry (`registry.json`)

The catalog maintains a centralized, machine-readable manifest at [`registry.json`](registry.json) for automated indexing, tooling, and package discovery:

```json
{
  "$schema": "https://agentskills.io/schema/registry.json",
  "name": "skills-catalog",
  "version": "1.0.0",
  "compatibility": {
    "antigravity": ">=2.0.0",
    "claude_code": ">=1.0.0",
    "codex": ">=1.0.0",
    "python": ">=3.9"
  },
  "context_standards": {
    "progressive_loading": true,
    "subagent_isolation": true,
    "targeted_file_slicing": true,
    "compact_tool_outputs": true
  },
  "skills": [
    {
      "name": "brd",
      "version": "1.0.0",
      "path": "skills/brd",
      "entrypoint": "SKILL.md",
      "readme": "README.md",
      "description": "Produces a compact Business Requirements Document — domain, personas, use cases with happy/negative paths and acceptance criteria, and in/out-of-scope boundaries — with a mandatory self-check for unsupported framing claims, contradictions, and orphaned scope items. Pure functional scope: WHAT and WHO, never HOW.",
      "triggers": ["/brd", "generate brd", "create business requirements", "draft brd", "business requirements document", "requirements analysis"],
      "runtimes": ["antigravity", "claude", "codex"],
      "tags": ["requirements-engineering", "product-management", "bakok", "ieee-29148", "business-analysis", "pure-functional-spec"],
      "license": "Apache-2.0"
    }
  ]
}
```

---

## 🧪 Testing & Quality Assurance

All skills, registry schemas, and validators within the catalog are tested and linted. You can use the **`uv` package manager** or standard Python:

### Using `uv` (Recommended)

```bash
# Run full test suite with pytest via uv
uv run pytest

# Run fast code linting via ruff
uv run ruff check .

# Run native unittest discovery via uv
uv run python -m unittest discover tests
```

### What the tests guarantee

| Test file | Fails when |
|---|---|
| `test_registry.py` | a registry entry lacks a required field, or its path, entrypoint, README or validator is missing |
| `test_consistency.py` | a skill's registry name, folder name and `SKILL.md` `name:` differ; a skill folder is unregistered; a `` `skills/<dir>/` `` reference points nowhere; a cited `tech-stack` directive doesn't exist; a Java version is hardcoded; a Java-using skill lacks the detect-then-ask rule; a design style maps to a missing `architecture-patterns` topic |
| `test_check_style.py` | the `design-style` checker misses a violation, flags a valid tree, or misdetects a style — in Java, Kotlin, C#, Python, TypeScript or Go |
| `test_validate_tutorial.py`, `test_validate_teach_me.py` | the structural validators accept a broken document or reject a valid one |

### Using Native Python CLI

```bash
# Run all unit test suites across the catalog
python3 -m unittest discover tests

# Run registry and context validation tests
python3 -m unittest tests/test_registry.py
```

---

## 🤝 Authoring & Contributing Skills

To contribute or add a new skill to `skills-catalog`:

1. **Create Skill Directory**:

   ```bash
   mkdir -p skills/<new_skill>/assets skills/<new_skill>/scripts
   ```
2. **Author `SKILL.md`**:

   - Add YAML frontmatter: `name`, `description`, `license`, `compatibility`
   - Define directives (behavioral rules) and the skill's execution process
   - Keep it focused: one workflow per skill, no scope variants
   - Example:
     ```yaml
     ---
     name: my-skill
     description: What this skill does and when to invoke it.
     license: Apache-2.0
     compatibility: Claude Code, OpenAI Codex, Google Antigravity 2
     ---
     # My Skill

     ## Directives
     1. [directive 1]
     2. [directive 2]
     ...

     ## Process
     [step 1] → [step 2] → ... → Output
     ```
3. **Author `README.md`**:

   - Comprehensive reference: Overview, What It Does, Input/Output, How It Works, When to Use
   - Include installation instructions with skill-specific examples
   - Link to upstream/downstream skills in the pipeline
4. **Add Assets & Schemas** (optional):

   - Place templates and schemas under `skills/<new_skill>/assets/`
   - Load on-demand in the skill, not inline in SKILL.md
5. **Add Tests** (optional):

   - Standalone validators under `skills/<new_skill>/scripts/`
   - Unit tests in `tests/test_validate_<new_skill>.py`
   - If the skill writes or explains Java, include the detect-then-ask Java version rule (the
     exact question *"Detected Java `<N>` (`<source>`)…"*) — `test_consistency.py` checks for it.
   - The folder name, the `name:` in `SKILL.md`, and the registry `name` must be identical.
6. **Register in `registry.json`**:

   - Add skill entry with: name, version, path, entrypoint, readme, description, triggers, runtimes, tags, license
   - Example:
     ```json
     {
       "name": "my-skill",
       "version": "1.0.0",
       "path": "skills/my-skill",
       "entrypoint": "SKILL.md",
       "readme": "README.md",
       "description": "...",
       "triggers": ["/my-skill", "invoke my skill"],
       "runtimes": ["antigravity", "claude", "codex"],
       "tags": ["tag1", "tag2"],
       "license": "Apache-2.0"
     }
     ```
7. **Update This Catalog**:

   - Add a row for the new skill in the [Available Skills](#-available-skills) table above
   - Run tests to ensure everything passes: `python3 -m unittest discover tests`

---

## 📄 License

Apache-2.0 © [Srikanth Kakumanu](https://github.com/srikanthkakumanu)

Licensed under the Apache License, Version 2.0 — see [`LICENSE`](LICENSE) for the full text.
