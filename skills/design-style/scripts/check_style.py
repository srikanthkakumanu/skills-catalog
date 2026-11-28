#!/usr/bin/env python3
"""
Language-agnostic dependency-direction checker for code organized in one of the design-style
skill's styles.

Usage:
    python3 check_style.py <src-root> --style {layered,ddd,fdd,ddd-fdd,clean,hexagonal}
                           [--lang auto|java|kotlin|python|typescript|go|csharp]
                           [--base-package com.example.ordering] [--framework-prefix NAME ...]
                           [--include-tests]
    python3 check_style.py <src-root> --detect [--lang ...]

<src-root> is the source directory of ONE bounded context (or one application with a single
context). Only import statements are parsed — nothing is compiled or executed.

How modules are identified:
  * java, kotlin, csharp  — by the declared package/namespace; the base package defaults to the
                            longest common prefix (override with --base-package).
  * python, typescript, go — by directory path relative to <src-root>; relative imports are
                            resolved, Go imports are matched against the module path in go.mod.

Layers are recognized by module-name segments (e.g. `domain`, `usecase`/`use_cases`, `adapter`,
`features`, `controllers`), so the same rules apply in every language.

Exit codes: 0 = no violations, 1 = violations (or the layout doesn't match the style),
2 = bad input (missing directory, no source files, unknown language).
"""

from __future__ import annotations

import argparse
import posixpath
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# ---------------------------------------------------------------------------------------------
# Languages
# ---------------------------------------------------------------------------------------------

EXTENSIONS = {
    "java": (".java",),
    "kotlin": (".kt",),
    "python": (".py",),
    "typescript": (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"),
    "go": (".go",),
    "csharp": (".cs",),
}
NAMESPACE_LANGS = {"java", "kotlin", "csharp"}

SKIP_DIRS = {
    "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", "bin", "obj",
    ".git", "vendor", ".next", "coverage", ".gradle", ".idea",
}
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs"}
TEST_FILE_RE = re.compile(r"(^test_.*\.py$|.*_test\.py$|^conftest\.py$|.*_test\.go$|.*\.(test|spec)\.[cm]?[jt]sx?$)")

# Imports a framework-free core (domain/entity, and Clean's usecase ring) must not use.
FRAMEWORKS = {
    "java": ("org.springframework", "jakarta.persistence", "javax.persistence", "org.hibernate",
             "io.quarkus", "io.micronaut", "jakarta.ws.rs", "jakarta.inject", "javax.inject"),
    "kotlin": ("org.springframework", "jakarta.persistence", "javax.persistence", "org.hibernate",
               "io.quarkus", "io.micronaut", "io.ktor", "org.jetbrains.exposed", "org.koin",
               "jakarta.inject", "javax.inject"),
    "python": ("fastapi", "django", "flask", "starlette", "sqlalchemy", "sqlmodel", "tortoise",
               "peewee", "pymongo", "motor", "celery", "dependency_injector", "injector", "rest_framework"),
    "typescript": ("@nestjs/", "express", "fastify", "koa", "next", "@prisma/client", "prisma",
                   "typeorm", "mongoose", "sequelize", "drizzle-orm", "react", "vue", "@angular/",
                   "inversify", "tsyringe"),
    "go": ("net/http", "database/sql", "github.com/gin-gonic/", "github.com/labstack/echo",
           "github.com/gofiber/", "github.com/go-chi/", "gorm.io/", "github.com/jmoiron/sqlx",
           "github.com/jackc/pgx", "go.mongodb.org/"),
    "csharp": ("Microsoft.AspNetCore", "Microsoft.EntityFrameworkCore", "System.Data",
               "Microsoft.Extensions.DependencyInjection", "Dapper"),
}

JAVA_PACKAGE_RE = re.compile(r"^\s*package\s+([\w.]+)\s*;?", re.MULTILINE)
JAVA_IMPORT_RE = re.compile(r"^\s*import\s+(?:static\s+)?([\w.]+?)(?:\.\*)?(?:\s+as\s+\w+)?\s*;?\s*$", re.MULTILINE)
CS_NAMESPACE_RE = re.compile(r"^\s*namespace\s+([\w.]+)", re.MULTILINE)
CS_USING_RE = re.compile(r"^\s*(?:global\s+)?using\s+(?:static\s+)?(?:\w+\s*=\s*)?([\w.]+)\s*;", re.MULTILINE)
PY_IMPORT_RE = re.compile(r"^[ \t]*import[ \t]+([\w., \t]+)", re.MULTILINE)
PY_FROM_RE = re.compile(r"^[ \t]*from[ \t]+(\.*)([\w.]*)[ \t]+import[ \t]+(?:\(([^)]*)\)|([\w*, \t]+))", re.MULTILINE)
TS_IMPORT_RE = re.compile(
    r"""(?:^|[\s;])(?:import|export)\s[^'"]*?from\s*['"]([^'"]+)['"]"""
    r"""|(?:^|[\s;])import\s*['"]([^'"]+)['"]"""
    r"""|\brequire\(\s*['"]([^'"]+)['"]\s*\)"""
    r"""|\bimport\(\s*['"]([^'"]+)['"]\s*\)""",
    re.MULTILINE,
)
GO_IMPORT_BLOCK_RE = re.compile(r"^\s*import\s*\((.*?)\)", re.MULTILINE | re.DOTALL)
GO_IMPORT_LINE_RE = re.compile(r'^\s*import\s+(?:[\w.]+\s+)?"([^"]+)"', re.MULTILINE)
GO_QUOTED_RE = re.compile(r'"([^"]+)"')
TS_EXT_RE = re.compile(r"\.(d\.ts|tsx?|jsx?|mjs|cjs)$")


@dataclass
class Import:
    internal: list[str] | None  # module segments relative to the context root, if internal
    external: str | None        # package/module name, if external
    raw: str


@dataclass
class SourceFile:
    path: Path
    lang: str
    module: list[str] | None          # segments relative to the context root; None = outside it
    imports: list[Import] = field(default_factory=list)
    in_subdir: bool = True            # path languages: False for files directly in the root


# ---------------------------------------------------------------------------------------------
# Style rules (language-neutral)
# ---------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class StyleRules:
    layers: dict[str, tuple[str, ...]]
    forbidden: tuple[tuple[str, str], ...]
    framework_free: tuple[str, ...] = ()
    required: tuple[str, ...] = ()
    feature_layer: str | None = None  # "" = every non-layer top-level module is a feature
    min_features: int = 0


STYLES: dict[str, StyleRules] = {
    "layered": StyleRules(
        layers={
            "controller": ("controller", "controllers", "web", "api", "rest", "routes", "routers", "views"),
            "service": ("service", "services"),
            "repository": ("repository", "repositories", "repo", "repos", "persistence", "dal"),
            "model": ("model", "models", "entity", "entities", "domain"),
        },
        forbidden=(
            ("controller", "repository"),
            ("service", "controller"),
            ("repository", "service"),
            ("repository", "controller"),
            ("model", "controller"),
            ("model", "service"),
            ("model", "repository"),
        ),
        required=("controller", "service"),
    ),
    "ddd": StyleRules(
        layers={
            "domain": ("domain",),
            "application": ("application",),
            "infra": ("infra", "infrastructure"),
            "api": ("api", "web", "interfaces", "http", "presentation"),
        },
        forbidden=(
            ("domain", "application"),
            ("domain", "infra"),
            ("domain", "api"),
            ("application", "infra"),
            ("application", "api"),
        ),
        framework_free=("domain",),
        required=("domain", "application"),
    ),
    "fdd": StyleRules(
        layers={"shared": ("shared", "common")},
        forbidden=(),
        feature_layer="",
        min_features=2,
    ),
    "ddd-fdd": StyleRules(
        layers={
            "domain": ("domain",),
            "infra": ("infra", "infrastructure"),
            "shared": ("shared", "common"),
            "features": ("features", "feature", "slices"),
        },
        forbidden=(
            ("domain", "infra"),
            ("domain", "shared"),
            ("domain", "features"),
            ("infra", "features"),
            ("shared", "features"),
        ),
        framework_free=("domain",),
        required=("domain",),
        feature_layer="features",
        min_features=1,
    ),
    "clean": StyleRules(
        layers={
            "entity": ("entity", "entities"),
            "usecase": ("usecase", "usecases", "use_cases", "use-cases", "use_case", "use-case"),
            "adapter": ("adapter", "adapters", "interface_adapters", "interface-adapters"),
            "config": ("config", "frameworks", "main", "bootstrap", "composition", "di"),
        },
        forbidden=(
            ("entity", "usecase"),
            ("entity", "adapter"),
            ("entity", "config"),
            ("usecase", "adapter"),
            ("usecase", "config"),
        ),
        framework_free=("entity", "usecase"),
        required=("entity", "usecase"),
    ),
    "hexagonal": StyleRules(
        layers={
            "domain": ("domain",),
            "application": ("application",),
            "adapter": ("adapter", "adapters", "infrastructure"),
        },
        forbidden=(
            ("domain", "application"),
            ("domain", "adapter"),
            ("application", "adapter"),
        ),
        framework_free=("domain",),
        required=("domain", "adapter"),
    ),
}

INBOUND_MARKERS = {"in", "inbound", "primary", "driving", "web", "http", "api", "rest", "cli"}
SERVICE_MARKERS = {"service", "services", "usecase", "usecases", "use_cases", "use-cases"}


@dataclass
class Finding:
    path: str
    rule: str
    message: str

    def __str__(self) -> str:
        return f"{self.path}: error: {self.rule}: {self.message}"


# ---------------------------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------------------------


def detect_language(root: Path, include_tests: bool = False) -> str | None:
    counts: Counter[str] = Counter()
    for path in iter_files(root, include_tests):
        for lang, exts in EXTENSIONS.items():
            if path.name.endswith(exts):
                counts[lang] += 1
    return counts.most_common(1)[0][0] if counts else None


def iter_files(root: Path, include_tests: bool):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_dirs = path.relative_to(root).parts[:-1]
        if any(d in SKIP_DIRS for d in rel_dirs):
            continue
        if not include_tests and (any(d in TEST_DIRS for d in rel_dirs) or TEST_FILE_RE.match(path.name)):
            continue
        yield path


def common_prefix(lists: list[list[str]]) -> list[str]:
    if not lists:
        return []
    prefix = []
    for segments in zip(*lists):
        if len(set(segments)) != 1:
            break
        prefix.append(segments[0])
    return prefix


def strip_ext(name: str) -> str:
    return TS_EXT_RE.sub("", name) if not name.endswith(".py") else name[:-3]


def path_module(rel: Path, lang: str) -> list[str]:
    parts = list(rel.parts[:-1])
    stem = strip_ext(rel.name)
    if lang == "go":
        return parts  # a Go package is its directory
    if stem not in {"__init__", "index", "mod"}:
        parts.append(stem)
    return parts


def find_go_module(root: Path) -> tuple[str, list[str]] | None:
    """Return (module path, root's path segments relative to the go.mod directory)."""
    for directory in [root, *root.parents]:
        gomod = directory / "go.mod"
        if gomod.is_file():
            match = re.search(r"^module\s+(\S+)", gomod.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
            if match:
                return match.group(1), list(root.relative_to(directory).parts)
    return None


def read_sources(
    root: Path, lang: str | None = None, base_package: str | None = None, include_tests: bool = False
) -> list[SourceFile]:
    lang = lang or detect_language(root, include_tests)
    if lang is None:
        return []
    exts = EXTENSIONS[lang]
    paths = [p for p in iter_files(root, include_tests) if p.name.endswith(exts)]
    if lang in NAMESPACE_LANGS:
        return _read_namespace_sources(paths, lang, base_package)
    return _read_path_sources(root, paths, lang)


def _read_namespace_sources(paths: list[Path], lang: str, base_package: str | None) -> list[SourceFile]:
    parsed = []
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="replace")
        if lang == "csharp":
            ns = CS_NAMESPACE_RE.search(text)
            imports = CS_USING_RE.findall(text)
        else:
            ns = JAVA_PACKAGE_RE.search(text)
            imports = JAVA_IMPORT_RE.findall(text)
        parsed.append((path, ns.group(1).split(".") if ns else [], imports))
    base = base_package.split(".") if base_package else common_prefix([p[1] for p in parsed if p[1]])

    def relative(segments: list[str]) -> list[str] | None:
        return segments[len(base):] if segments[: len(base)] == base else None

    def strip_type_names(segments: list[str]) -> list[str]:
        # java/kotlin import a type (`a.b.Order`, `a.b.Order.Line`); packages are lowercase by convention
        if lang == "csharp":
            return segments
        for i, segment in enumerate(segments):
            if segment[:1].isupper():
                return segments[:i]
        return segments

    files = []
    for path, package, imports in parsed:
        resolved = []
        for raw in imports:
            rel = relative(strip_type_names(raw.split(".")))
            resolved.append(Import(rel, None if rel is not None else raw, raw))
        files.append(SourceFile(path, lang, relative(package), resolved))
    return files


def _read_path_sources(root: Path, paths: list[Path], lang: str) -> list[SourceFile]:
    top_level = {p.name for p in root.iterdir() if p.is_dir()} | {
        strip_ext(p.name) for p in root.iterdir() if p.is_file()
    }
    go_module = find_go_module(root) if lang == "go" else None

    def internal_absolute(segments: list[str]) -> list[str] | None:
        if segments and segments[0] == root.name:
            return segments[1:]
        if segments and segments[0] in top_level:
            return segments
        return None

    files = []
    for path in paths:
        rel = path.relative_to(root)
        module = path_module(rel, lang)
        text = path.read_text(encoding="utf-8", errors="replace")
        imports: list[Import] = []
        if lang == "python":
            for group in PY_IMPORT_RE.findall(text):
                for name in group.split(","):
                    name = name.strip().split(" as ")[0].strip()
                    if name:
                        seg = internal_absolute(name.split("."))
                        imports.append(Import(seg, None if seg is not None else name, name))
            package_dir = list(rel.parts[:-1])
            for dots, mod, paren_names, line_names in PY_FROM_RE.findall(text):
                names = paren_names or line_names
                mod_segments = [s for s in mod.split(".") if s]
                if dots:
                    up = len(dots) - 1
                    if up > len(package_dir):
                        continue
                    target = package_dir[: len(package_dir) - up] + mod_segments
                    internal = target
                else:
                    internal = internal_absolute(mod_segments)
                for name in (n.strip().split(" as ")[0] for n in names.replace("\n", ",").split(",")):
                    if not name:
                        continue
                    if internal is not None:
                        imports.append(Import(internal + ([] if name == "*" else [name]), None, f"{dots}{mod}.{name}"))
                    else:
                        imports.append(Import(None, mod, mod))
        elif lang == "typescript":
            for groups in TS_IMPORT_RE.findall(text):
                spec = next(g for g in groups if g)
                if spec.startswith("."):
                    joined = posixpath.normpath(posixpath.join(*(rel.parts[:-1] or (".",)), spec))
                    if joined.startswith(".."):
                        imports.append(Import(None, spec, spec))
                        continue
                    segments = [s for s in strip_ext(joined).split("/") if s and s != "."]
                    if segments and segments[-1] == "index":
                        segments = segments[:-1]
                    imports.append(Import(segments, None, spec))
                elif spec.startswith(("@/", "~/")):
                    segments = [s for s in strip_ext(spec[2:]).split("/") if s]
                    imports.append(Import(segments, None, spec))
                else:
                    seg = internal_absolute([s for s in strip_ext(spec).split("/") if s])
                    imports.append(Import(seg, None if seg is not None else spec, spec))
        elif lang == "go":
            specs = GO_IMPORT_LINE_RE.findall(text)
            for block in GO_IMPORT_BLOCK_RE.findall(text):
                specs.extend(GO_QUOTED_RE.findall(block))
            prefix = None
            if go_module:
                module_path, root_rel = go_module
                prefix = "/".join([module_path, *root_rel])
            for spec in specs:
                if prefix and (spec == prefix or spec.startswith(prefix + "/")):
                    imports.append(Import([s for s in spec[len(prefix):].split("/") if s], None, spec))
                elif not prefix and internal_absolute(spec.split("/")) is not None:
                    imports.append(Import(internal_absolute(spec.split("/")), None, spec))
                else:
                    imports.append(Import(None, spec, spec))
        files.append(SourceFile(path, lang, module, imports, in_subdir=len(rel.parts) > 1))
    return files


# ---------------------------------------------------------------------------------------------
# Checking
# ---------------------------------------------------------------------------------------------


def classify(segments: list[str] | None, rules: StyleRules, in_subdir: bool = True) -> tuple[str | None, str | None]:
    """Return (layer, feature) for module segments relative to the context root."""
    if segments is None:
        return None, None
    segments = [s.lower() for s in segments]
    alias_to_layer = {alias: layer for layer, aliases in rules.layers.items() for alias in aliases}
    if rules.feature_layer == "":
        if not segments:
            return None, None
        top = segments[0]
        if top in alias_to_layer:
            return alias_to_layer[top], None
        return ("feature", top) if in_subdir else (None, None)
    for i, segment in enumerate(segments):
        if segment in alias_to_layer:
            layer = alias_to_layer[segment]
            feature = segments[i + 1] if layer == rules.feature_layer and i + 1 < len(segments) else None
            return layer, feature
    return None, None


def is_framework(name: str, lang: str, extra: tuple[str, ...]) -> bool:
    sep = "." if lang in NAMESPACE_LANGS or lang == "python" else "/"
    for prefix in FRAMEWORKS.get(lang, ()) + extra:
        if prefix.endswith(("/", ".")):
            if name.startswith(prefix):
                return True
        elif name == prefix or name.startswith(prefix + sep):
            return True
    return False


def is_inbound_adapter(segments: list[str]) -> bool:
    segments = [s.lower() for s in segments]
    return any(
        s in {"adapter", "adapters", "infrastructure"} and nxt in INBOUND_MARKERS
        for s, nxt in zip(segments, segments[1:])
    )


def is_service_impl(segments: list[str]) -> bool:
    segments = [s.lower() for s in segments]
    return (
        "application" in segments
        and not ({"port", "ports"} & set(segments))
        and bool(SERVICE_MARKERS & set(segments))
    )


def check(
    files: list[SourceFile], style: str, root: Path | None = None, framework_prefixes: tuple[str, ...] = ()
) -> list[Finding]:
    rules = STYLES[style]
    findings: list[Finding] = []
    seen_layers: set[str] = set()
    seen_features: set[str] = set()

    def show(path: Path) -> str:
        if root is not None:
            try:
                return str(path.relative_to(root))
            except ValueError:
                pass
        return str(path)

    feature_dirs = {f.module[0].lower() for f in files if f.module and f.in_subdir}
    for f in files:
        layer, feature = classify(f.module, rules, f.in_subdir)
        if layer:
            seen_layers.add(layer)
        if feature:
            seen_features.add(feature)
        for imp in f.imports:
            if imp.external is not None:
                if layer in rules.framework_free and is_framework(imp.external, f.lang, framework_prefixes):
                    findings.append(Finding(show(f.path), "framework-free",
                                            f"`{layer}` must not import framework `{imp.raw}`"))
                continue
            target_in_subdir = rules.feature_layer != "" or bool(imp.internal and imp.internal[0].lower() in feature_dirs)
            to_layer, to_feature = classify(imp.internal, rules, target_in_subdir)
            if layer and to_layer and (layer, to_layer) in rules.forbidden:
                findings.append(Finding(show(f.path), "dependency-direction",
                                        f"`{layer}` must not depend on `{to_layer}` (`{imp.raw}`)"))
            if feature and to_feature and feature != to_feature:
                findings.append(Finding(show(f.path), "feature-isolation",
                                        f"feature `{feature}` must not import feature `{to_feature}` (`{imp.raw}`); share via `shared`"))
            if style == "hexagonal" and f.module and imp.internal and is_inbound_adapter(f.module) and is_service_impl(imp.internal):
                findings.append(Finding(show(f.path), "inbound-port",
                                        f"driving adapter must call an inbound port, not the service implementation (`{imp.raw}`)"))

    missing = [layer for layer in rules.required if layer not in seen_layers]
    if missing or len(seen_features) < rules.min_features:
        expected = ", ".join("/".join(rules.layers[layer][:3]) for layer in (missing or rules.required)) or "feature modules"
        findings.insert(0, Finding(
            str(root) if root else "<root>", "layout",
            f"tree does not look like `{style}`: expected modules {expected}"
            + (f" and at least {rules.min_features} feature slice(s)" if rules.min_features else ""),
        ))
    return findings


def detect(files: list[SourceFile]) -> list[tuple[str, int]]:
    """Rank styles whose layout matches, fewest violations first; ties go to the more specific style."""
    specificity = {"hexagonal": 0, "clean": 1, "ddd-fdd": 2, "ddd": 3, "fdd": 4, "layered": 5}
    ranking = []
    for style in STYLES:
        findings = check(files, style)
        if not any(f.rule == "layout" for f in findings):
            ranking.append((style, len(findings)))
    return sorted(ranking, key=lambda item: (item[1], specificity[item[0]]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check dependency direction against a design style, in any supported language.")
    parser.add_argument("root", type=Path, help="source directory of one bounded context")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--style", choices=sorted(STYLES), help="style to check against")
    group.add_argument("--detect", action="store_true", help="report which style the tree matches")
    parser.add_argument("--lang", default="auto", choices=["auto", *EXTENSIONS], help="source language (default: auto)")
    parser.add_argument("--base-package", help="java/kotlin/csharp: root package of the context (default: common prefix)")
    parser.add_argument("--framework-prefix", action="append", default=[], help="extra framework import prefix (repeatable)")
    parser.add_argument("--include-tests", action="store_true", help="also check test files")
    args = parser.parse_args(argv)

    if not args.root.is_dir():
        print(f"error: directory not found: {args.root}", file=sys.stderr)
        return 2
    lang = None if args.lang == "auto" else args.lang
    files = read_sources(args.root, lang, args.base_package, args.include_tests)
    if not files:
        print(f"error: no supported source files under {args.root}", file=sys.stderr)
        return 2
    lang = files[0].lang

    if args.detect:
        ranking = detect(files)
        if not ranking:
            print(f"{args.root}: no known style detected ({lang})")
            return 1
        for style, violations in ranking:
            print(f"{style}: {violations} violation(s)")
        best, violations = ranking[0]
        print(f"detected: {best} ({lang})" + ("" if violations == 0 else f" with {violations} violation(s)"))
        return 0

    findings = check(files, args.style, args.root, tuple(args.framework_prefix))
    for finding in findings:
        print(finding)
    if not findings:
        print(f"{args.root}: OK ({args.style}, {lang}, {len(files)} files)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
