# Observability Skill

**Observability reference for Spring Boot 4: service-wide Actuator/Micrometer/OTLP telemetry, plus Spring AI-specific model observability.**

## Overview

A Spring Boot 4.x / Java 17+ (project-confirmed version) reference collection for observability concerns, promoted from
`implementation-guide`'s internal guide catalog into a standalone, directly-triggerable skill.
It groups 2 topic(s), each its own self-contained reference with a directive
`SKILL.md`, bad-vs-good `examples/`, and (where applicable) copy-paste `templates/`.

**Java version:** never assumed. Before writing Java, the skill uses the project's confirmed
version (`tech-stack.md`'s `Language runtime` row) or detects it (`build.gradle` toolchain,
`.java-version`, `java -version`) and asks you once — see `SKILL.md` → Java Version. Code never
uses a feature newer than that version.

## What It Covers

| Topic | What it covers | Path |
|---|---|---|
| `production-observability` | Actuator, Micrometer Observation & Tracing, OpenTelemetry/OTLP export, structured logging, health probes, dashboards, alerts. | `production-observability/` |
| `ai-observability` | Spring AI model observations, token usage, latency, cost attribution, prompt/completion logging. | `ai-observability/` |

## When to Use

Invoke this skill directly when working on a Spring Boot 4.x / Java 17+ (project-confirmed version) project and the task
matches one of the topics above. It is also resolved automatically by the `implementation-guide`
skill: once `tech-stack.md` confirms a context's stack, `implementation-guide` cites the matching
topic path here (`skills/observability/<topic>/`) when generating project conventions.

**Do NOT use this skill for:**

- Deciding whether a project should use this stack at all — that's `tech-stack`'s job.
- Non-Spring Boot 4 or pre-Java-17 contexts — see the Python conventions under
  `skills/implementation-guide/conventions/python/` instead.

## Installation & Activation

### Install

```bash
cd <path-to>/skills-catalog

# Install to all runtimes (symlinks)
./install.sh --skill observability

# Install via file copy
./install.sh --skill observability --mode copy

# Install to a specific runtime
./install.sh --skill observability --target claude

# Force-reinstall
./install.sh --skill observability --force
```

For general installation details and troubleshooting, see the
[**Installation & Deployment**](../../README.md#-installation--deployment) section in the root README.

### Invocation

Use natural language or a slash command:

```text
/observability production observability

production observability
ai observability
```

## Files

- **`SKILL.md`** — Entrypoint; topic index and how-to-use pointer
- **`README.md`** — This file; user-facing reference documentation
- **`production-observability/`** — `SKILL.md` (directive), `examples/` (bad vs good), `templates/`/`agents/` where present
- **`ai-observability/`** — `SKILL.md` (directive), `examples/` (bad vs good), `templates/`/`agents/` where present

## Out of Scope

- Architecture, stack, or requirement decisions — those belong to the upstream pipeline
  (`brd` → `req-nfr-analysis` → `architecture-decisions` → `detailed-design` → `tech-stack` → `prd`).
- Merging or rewriting topic content into one document — each topic stays independently
  addressable and citable by name from `tech-stack`'s playbooks.
