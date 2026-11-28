# POC Spec Skill

**Version:** 1.0.0 | **Status:** Supported | **License:** Apache-2.0

**Turns a business requirement into one concise, implementation-ready `SPEC.md` for a time-boxed proof of concept.**

## Overview

This skill is built for timed assignments and take-homes: about **75 minutes** end to end, with about **35 minutes** of coding. You give it a business requirement. It decides what the requirement leaves unsaid, verifies every expected number, and writes a single `SPEC.md`. You then use the spec's built-in prompts to generate the tests and the code.

It writes the spec only. It never writes application code or test code.

## What It Does

1. **Reads the requirement**: from inline text or a file path. It asks if the requirement is empty, and asks before overwriting an existing `SPEC.md`.
2. **Extracts and assumes**: lists the explicit requirements and records a numbered assumption wherever the requirement is unclear. It decides instead of offering options.
3. **Hunts for gaps**: missing or empty inputs, wrong types, duplicates, limits, rounding, text handling, error mapping (HTTP status, CLI exit codes), security defaults, determinism. Each gap gets a decision and a functional requirement.
4. **Designs the minimal shape**: a pure core, one service, and thin API/CLI adapters (YAGNI).
5. **Writes verified worked examples**: every expected value is computed (with a quick `python3` check), never guessed.
6. **Designs unit test cases with edge cases**: 15–30 concrete cases across happy-path, boundary, empty, invalid, duplicate, ordering, precision, text, error-mapping, determinism, contract, and security categories.
7. **Self-checks**: every FR has an AC, every AC and every gap has a test case, every number is re-verified, and the build fits the 35-minute coding budget.

## Input

- A business requirement as text: `/poc <requirement>`
- Or a path to a file that contains it: `/poc requirements.txt`

A tech stack or constraints inside the requirement override the default stack (Python 3.11, FastAPI, Pydantic v2, pytest, httpx; local, deterministic, bound to `127.0.0.1`). If the stack is Java, the skill never assumes a version: it detects one (`build.gradle` toolchain, `.java-version`/`.sdkmanrc`/`.tool-versions`, `java -version`), asks you once with the detected version first, and records it in §3 Tech Stack.

## Output: `SPEC.md`

```text
# SPEC — <Project Name>
## 1. Overview
## 2. Assumptions
## 3. Tech Stack
## 4. Rules (MUST)
## 5. Project Layout
## 6. Data Contract              (sample input + verified expected output)
## 7. Core Logic                 (decision order, exact messages, worked examples)
## 8. Functional Requirements
## 9. Non-Functional Requirements
## 10. Edge Cases & Gap Decisions
## 11. Acceptance Criteria       (Given/When/Then, linked to FRs)
## 12. Unit Test Cases           (TC-ID | AC | Category | test | input | expected)
## 13. Implementation Order      (minutes, total ≤ 35)
## 14. Out of Scope
## 15. Definition of Done
## 16. Test-Generation Prompt    (ready to paste)
## 17. Code-Generation Prompt    (ready to paste)
```

The spec is capped at about 300 lines.

## Suggested 75-Minute Workflow

| Step | Action | Time |
| :-- | :-- | :-- |
| 1 | `/poc <requirement>` creates `SPEC.md`. Skim the assumptions | ~10 min |
| 2 | Paste the §16 prompt to write the tests first (they fail until code exists) | ~10 min |
| 3 | Paste the §17 prompt to implement the code until every test passes | ~25 min |
| 4 | Fix any remaining failures | ~15 min |
| 5 | Review the README and submit | ~10 min |
| — | Buffer | ~5 min |

## When to Use

- Timed coding assessments and take-home assignments
- Quick proofs of concept where a clear, testable spec matters more than long documents
- Turning a loose requirement into acceptance criteria and edge-case tests before coding

**Do NOT use this skill for:**

- Full product requirement pipelines. Use [`brd`](../brd/README.md) → … → [`prd`](../prd/README.md)
- Architecture decision records or long design documents. Use [`architecture-decisions`](../architecture-decisions/README.md) or [`detailed-design`](../detailed-design/README.md)
- Writing the code itself. Run the §16 and §17 prompts from the generated `SPEC.md`

## Installation & Activation

### Install

```bash
# Install to all runtimes (symlinks)
./install.sh --skill poc

# Install via file copy (if symlinks don't work)
./install.sh --skill poc --mode copy

# Install to a specific runtime
./install.sh --skill poc --target claude
```

For general installation details, see the [**Installation & Deployment**](../../README.md#-installation--deployment) section in the root README.

### Invocation

```text
/poc Build a local tool that scores model answers against reference answers and returns a per-item score and a batch summary.

/poc docs/assignment.txt

spec this requirement: a REST API that deduplicates uploaded contact lists
```

## Files

- **SKILL.md**: directives, process, edge-case checklist, and the `SPEC.md` template
- **README.md**: this file

## See Also

- [BRD](../brd/README.md): the full requirements pipeline, for larger projects
- [Testing](../testing/README.md): Spring Boot test structure reference
- [Agent Skills Catalog](../../README.md): complete skill listing and installation guide

## License

Apache-2.0 © [Srikanth Kakumanu](https://github.com/srikanthkakumanu)
