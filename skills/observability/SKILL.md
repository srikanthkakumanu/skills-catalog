---
name: observability
description: >
  Observability reference for Spring Boot 4: service-wide Actuator/Micrometer/OTLP telemetry, plus Spring AI-specific model observability. Covers 2 topic(s): production-observability, ai-observability.
  Resolved by the implementation-guide skill for confirmed Spring Boot 4.x / Java 17+
  contexts, cited from tech-stack playbooks by topic name; each topic can also be read directly.
license: Apache-2.0
compatibility: Claude Code, OpenAI Codex, Google Antigravity 2
---
# Observability Skill

Observability reference for Spring Boot 4: service-wide Actuator/Micrometer/OTLP telemetry, plus Spring AI-specific model observability.

## Topics

| Topic | Use when |
|---|---|
| [`production-observability/`](production-observability/SKILL.md) | Actuator, Micrometer Observation & Tracing, OpenTelemetry/OTLP export, structured logging, health probes, dashboards, alerts. |
| [`ai-observability/`](ai-observability/SKILL.md) | Spring AI model observations, token usage, latency, cost attribution, prompt/completion logging. |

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

- Anything outside the 2 topic(s) listed above — this skill covers only Spring Boot 4.x / Java 17+ observability concerns.
- Choosing whether a project uses this stack at all — that's `tech-stack`'s decision, cited via its playbooks' "Implementation detail" lines.
- Inlining topic content elsewhere — the topic's own `SKILL.md` is the reference; point to it, don't copy it.
