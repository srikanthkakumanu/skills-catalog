---
name: poc
description: Turns a business requirement into one concise, implementation-ready SPEC.md for a time-boxed proof of concept (about 75 minutes end to end, about 35 minutes of coding). Covers assumptions, tech stack, rules, data contract with verified expected outputs, core logic, FR/NFR tables, edge-case and gap decisions, testable acceptance criteria, unit test cases including edge cases, implementation order, and ready-to-paste test-generation and code-generation prompts. Use when asked to "poc this", "spec this requirement", "create SPEC.md", or to prepare an assignment or take-home before coding. Produces the spec only, never the code.
license: Apache-2.0
compatibility: Claude Code, OpenAI Codex, Google Antigravity 2
argument-hint: "<business requirement text, or a path to a file containing it>"
---
# POC Spec Skill

Input requirement: $ARGUMENTS

## Directives

1. **One output file:** `SPEC.md` in the current working directory. Write no code except function
   signatures, schemas, and snippets of 5 lines or fewer.
2. **Decide, don't offer options.** When the requirement is silent, choose the simplest sensible
   behavior and record it under Assumptions. Ask the user only if the requirement is empty or
   contradicts itself — or, for a Java stack, to confirm the Java version (Directive 7).
3. **Time box:** the scope must be buildable in about **35 minutes** of coding by Claude, including
   tests. Move everything else to Out of Scope.
4. **Verified numbers:** every expected value in examples and ACs (scores, totals, averages,
   counts, rounding) MUST be computed, not guessed. If it involves arithmetic or text rules,
   check it with a quick `python3 -c` run before writing it down.
5. **Exact strings:** user-visible text (error messages, reasons, status values) is written
   verbatim, so tests can assert it.
6. **Traceability:** each FR has at least one AC. Each AC is Given/When/Then, testable, and names
   its FR and its test file.
7. **Default stack** when the requirement names none: Python 3.11, FastAPI, Pydantic v2, Uvicorn,
   pytest, httpx (`ASGITransport`, no real ports). Add an argparse CLI only if the requirement implies
   file or batch input. Local and deterministic, with no external calls, no env vars, and the server bound to `127.0.0.1`.
   **Java stack** (named in the requirement, or chosen by the user): never assume the Java version.
   Detect it (`build.gradle` toolchain → `.java-version` / `.sdkmanrc` / `.tool-versions` →
   `java -version`) and ask once, detected version first: *"Detected Java `<N>` (`<source>`). Use
   Java `<N>` for this POC, or pick another?"* Record it in §3 Tech Stack and use only features
   available in that version (pattern-matching `switch` and virtual threads need 21+).
8. **Design shape:** a pure core (business logic, no I/O), one service layer, and thin adapters (API/CLI)
   that all call the same service. No speculative abstractions (YAGNI).
9. **Size:** at most about 300 lines. Simple English. Prefer tables to prose.
10. **Concrete test cases:** every unit test case gives the exact input and the exact expected result
    (value, message, HTTP status, or exit code). Each case has a category and links to an AC.
    Group similar cases so they can use `pytest.mark.parametrize`. Expected values are verified
    as in Directive 4.

## Input Handling

- If `$ARGUMENTS` is empty, ask the user to paste the business requirement, then stop.
- If `$ARGUMENTS` is a path to an existing file, read that file as the requirement.
- If the requirement includes a tech stack or constraints, they override the default stack.
- If `SPEC.md` already exists in the cwd, ask before overwriting it.

## Process

1. **Extract.** List every explicit requirement, keeping the user's wording.
2. **Assume.** Write numbered assumptions for anything that is unclear.
3. **Gap hunt.** Check each item below and add a decision plus an FR for every one that applies:
   - missing, null, empty, or whitespace-only inputs
   - wrong types (numbers vs strings, booleans), extra fields
   - duplicates (ids, keys), ordering of results
   - limits: max items, max size, empty collections, division by zero
   - rounding and precision, and where rounding happens
   - text handling: case, whitespace, Unicode, punctuation
   - error mapping: HTTP status codes, CLI exit codes, stderr vs stdout
   - security defaults (bind host, no secrets in logs), determinism (no time or randomness in output)
   - startup and runtime environment (Python version, how to run)
4. **Design.** Choose the minimal layout and the data contract (input, output, sample, expected output).
5. **Worked examples.** Build 5–10 example rows that cover the happy path, a boundary, and each
   zero or error branch. Verify every value (Directive 4).
6. **Design unit test cases.** Aim for 15–30 cases. Go through this edge-case checklist and add
   every case that applies:
   - **Happy path:** typical valid input, and the full sample input from §6.
   - **Boundaries:** 0, 1, max, max+1 (items, lengths, thresholds, scores).
   - **Empty or missing values:** empty collection, null, empty string, whitespace-only.
   - **Invalid input:** wrong types, missing required fields, malformed JSON, extra fields.
   - **Duplicates and ordering:** duplicate ids or keys, output order matches input order.
   - **Precision:** rounding edges, division by zero, very small or large numbers.
   - **Text:** case, extra whitespace, Unicode, punctuation-only, very long strings.
   - **Error mapping:** exact message, HTTP status, CLI exit code, and stderr vs stdout.
   - **Determinism:** the same input twice gives identical output.
   - **Interface contract:** API status code and body shape; CLI via stdin, file, and a missing or bad file.
   - **Security defaults:** default bind host, and no secrets in output.

   Every AC needs at least 1 case, and every gap decision in §10 needs at least 1 edge case.
7. **Write `SPEC.md`** using the template below, with the sections in order.
8. **Self-check before saving:**
   - Every FR maps to an AC, and every AC maps to an FR.
   - Every AC and every §10 gap has at least 1 test case in §12.
   - Every number has been re-verified (worked examples, expected output, test-case expectations), and
     the sample expected output matches the worked examples.
   - No two rules contradict each other.
   - The implementation step estimates add up to 35 minutes or less.
9. **Report** in at most 6 lines: the file path, FR, AC, and test-case counts, the top 3 assumptions,
   and "Next: run the §16 prompt (tests), then the §17 prompt (code)".

## Output Template: `SPEC.md`

```markdown
# SPEC — <Project Name>

> Source requirement: <one-line summary>. Time box: 35 min coding.

## 1. Overview
Goal (2–3 lines) · Users · Non-goals (bullets)

## 2. Assumptions
A-1 … A-n (one line each)

## 3. Tech Stack
| Layer | Choice | Version |

## 4. Rules (MUST)
Numbered: purity of core, shared service, determinism, exact strings, safe defaults, no extra deps.

## 5. Project Layout
Tree of every file to create, with a one-line purpose each.

## 6. Data Contract
Input schema table (field | type | required | rule) · Output schema table ·
Sample input (JSON) · Expected output (JSON, verified).

## 7. Core Logic
Plain-words explanation · Decision order (numbered or tree, exact branch order) ·
Exact messages table · Worked examples table (input → expected output, verified).

## 8. Functional Requirements
| ID | Requirement |

## 9. Non-Functional Requirements
| ID | Requirement |   (determinism, performance bound, security default, testability, docs)

## 10. Edge Cases & Gap Decisions
| Gap | Decision | FR |

## 11. Acceptance Criteria
| ID | FR | Given / When / Then | Test file |

## 12. Unit Test Cases
| TC-ID | AC | Category | Test file::test name | Input | Expected |
Categories: happy · boundary · empty · invalid · duplicate · ordering · precision · text ·
error-mapping · determinism · contract · security. Every edge case from §10 appears here.
Fixtures/helpers: (e.g. ASGI client helper, sample-input loader, tmp_path files).

## 13. Implementation Order
| Step | What | Files | Minutes |   (total ≤ 35)

## 14. Out of Scope
Bullets.

## 15. Definition of Done
Checklist: every TC in §12 implemented and passing via `pytest`, sample run matches §6 expected
output, README written.

## 16. Test-Generation Prompt
(fenced text block, ready to paste)
Write pytest unit tests for every test case in SPEC.md §12, exactly as specified. Use the named
test files and test names. Use `pytest.mark.parametrize` for cases that share a shape. Test the
API in-process with httpx `ASGITransport` and never open real ports. Test the CLI through stdin,
a file, and a bad file, asserting the exit code, stdout, and stderr. Assert exact values, messages,
status codes, and exit codes, never just "truthy". Do not mock the pure core logic. If you notice a
clearly missing edge case, add it as an extra test marked `# extra`. Do not change any expected
values from §12. Run `pytest`. Failures are expected until the code exists. Report the count of
tests per file.

## 17. Code-Generation Prompt
(fenced text block, ready to paste)
Implement the project exactly as specified in SPEC.md. Follow the §13 order. Create every file in §5.
Make all §12 tests pass without weakening, skipping, or deleting any test. Use only the stack in §3.
Run `pytest` after each step and fix failures before moving on. Do not add features beyond SPEC.md.
Finish with a README (setup, run API/CLI, sample curl, logic summary, assumptions, trade-offs)
and confirm the sample input produces the expected output in §6.
```

## Out of Scope (for this skill)

- Writing application code or test code. The §16 prompt writes the tests and the §17 prompt writes
  the code, in later steps.
- Long-form architecture docs, ADR logs, or multi-phase roadmaps.
