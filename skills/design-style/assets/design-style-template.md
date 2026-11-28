# Design Style — <Requirement / Context Name>

> Source requirement: <one-line summary>. Style: **`<style>`** (<recommended | user-selected over
> recommendation `<recommended style>`>). Language / framework: <language> <version> + <framework>
> (<detected from … | user-selected | language-neutral>).

## 1. Decision

| Signal | Evidence (≤10 words) | Present? |
|---|---|---|
| R — rule complexity / change rate | <quote or FR-ID> | yes / no |
| C — CRUD / dashboard / speed | | |
| F — many features | | |
| P — replaceability / framework-free tests | | |
| X — external systems / driving channels | | |
| S — future split / several teams | | |

Existing code: <detected style from `check_style.py --detect` | none>.

| Recommended | Why | Cost / main risk |
|---|---|---|
| `<style>` | <signals> | <from the style card> |

## 2. Module Layout

```
<root>/
└── <tree from the style card, in the language's module unit and naming convention
     (assets/languages.md), with this requirement's context, aggregate, feature and port names>
```

## 3. Rule Ownership

| # | Business rule (from the requirement) | Owning type / function | Why there |
|---|---|---|---|
| 1 | <rule, verbatim or close> | `<module>.<Type>.<method>` (or `<module>.<function>`) | <style rule: aggregate invariant / handler rule / interactor rule> |

## 4. Dependency Rules

```
<dependency diagram from the style card, with this requirement's package names>
```

- <rule 1, e.g. `domain` imports no web framework or ORM (for this language: …)>
- <rule 2>

## 5. Request Flow — <representative use case>

```
<adapter/controller> → <port/boundary/handler> → <domain> → <persistence> → response
```

## 6. Test Plan

| Test | Level | Runs without framework/DB? | Covers |
|---|---|---|---|
| `<test name per language convention>` | domain / interactor / service-through-ports / API | yes / no | <rules #> |

## 7. Recipes

- **Add a capability:** <what to create, where>
- **Change a shared rule:** <where — one place or which handlers>

## 8. Verification

```bash
python3 <skill-dir>/scripts/check_style.py <src-dir> --style <style> --lang <lang>
```

Unsupported language: the card's dependency-rule checklist, completed by hand:

- [ ] <checklist item>

## 9. Alternatives Considered

| Style | Wins if… | Why not now |
|---|---|---|
| `<alt 1>` | | |
| `<alt 2>` | | |
