#!/usr/bin/env python3
"""
Unit tests for the design-style skill's language-agnostic import-direction checker.

Every style is exercised in every supported language from one language-neutral tree
description, so the rules are proven to be the same regardless of language.
"""

import importlib.util
import posixpath
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "design-style"
CHECKER_PATH = SKILL_DIR / "scripts" / "check_style.py"

spec = importlib.util.spec_from_file_location("check_style", CHECKER_PATH)
check_style = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = check_style
spec.loader.exec_module(check_style)

FW = "<framework>"  # replaced by a real framework import per language

# Language-neutral trees: {module path: [dependencies]}. A dependency is another module path or FW.
VALID_TREES = {
    "ddd": {
        "domain": [],
        "application": ["domain"],
        "infra": ["domain", FW],
        "api": ["application", FW],
    },
    "fdd": {
        "submitclaim": ["shared", FW],
        "approveclaim": ["shared"],
        "shared": [FW],
    },
    "ddd-fdd": {
        "domain": [],
        "infra": ["domain", FW],
        "features/submitclaim": ["domain", "shared"],
        "features/approveclaim": ["domain"],
        "shared": ["domain"],
    },
    "clean": {
        "entity": [],
        "usecase/port": ["entity"],
        "usecase/submitclaim": ["entity", "usecase/port"],
        "adapter/web": ["usecase/submitclaim", FW],
        "adapter/persistence": ["usecase/port", FW],
        "config": ["usecase/submitclaim", FW],
    },
    "hexagonal": {
        "domain": [],
        "application/port/inbound": ["domain"],
        "application/port/outbound": ["domain"],
        "application/service": ["application/port/inbound", "application/port/outbound", FW],
        "adapter/inbound/web": ["application/port/inbound", "domain", FW],
        "adapter/outbound/persistence": ["application/port/outbound", FW],
    },
    "layered": {
        "controller": ["service", FW],
        "service": ["repository", "model"],
        "repository": ["model", FW],
        "model": [FW],
    },
}

# One violation per style: (module, bad dependency, expected rule)
VIOLATIONS = {
    "ddd": ("domain", FW, "framework-free"),
    "fdd": ("approveclaim", "submitclaim", "feature-isolation"),
    "ddd-fdd": ("features/approveclaim", "features/submitclaim", "feature-isolation"),
    "clean": ("usecase/submitclaim", "adapter/persistence", "dependency-direction"),
    "hexagonal": ("adapter/inbound/web", "application/service", "inbound-port"),
    "layered": ("controller", "repository", "dependency-direction"),
}


def pascal(path: str) -> str:
    return ".".join(part.capitalize() for part in path.split("/"))


class Writer:
    """Writes one language's source files for a neutral tree. Returns the root to check."""

    framework: str
    ext: str

    def write(self, tmp: Path, tree: dict[str, list[str]]) -> Path:
        raise NotImplementedError


class JavaWriter(Writer):
    framework, base, semi = "org.springframework.stereotype.Component", "com.acme.claims", ";"

    def write(self, tmp, tree):
        for i, (module, deps) in enumerate(tree.items()):
            pkg = f"{self.base}.{module.replace('/', '.')}"
            folder = tmp.joinpath(*pkg.split("."))
            folder.mkdir(parents=True, exist_ok=True)
            lines = [f"package {pkg}{self.semi}", ""]
            for dep in deps:
                target = self.framework if dep == FW else f"{self.base}.{dep.replace('/', '.')}.Thing"
                lines.append(f"import {target}{self.semi}")
            (folder / f"Type{i}{self.ext}").write_text("\n".join(lines) + f"\n\nclass Type{i}\n", encoding="utf-8")
        return tmp


class KotlinWriter(JavaWriter):
    framework, semi, ext = "org.springframework.stereotype.Component", "", ".kt"


JavaWriter.ext = ".java"


class CSharpWriter(Writer):
    framework, ext = "Microsoft.AspNetCore.Mvc", ".cs"

    def write(self, tmp, tree):
        for i, (module, deps) in enumerate(tree.items()):
            folder = tmp.joinpath(*module.split("/"))
            folder.mkdir(parents=True, exist_ok=True)
            usings = [f"using {self.framework if d == FW else 'Acme.Claims.' + pascal(d)};" for d in deps]
            body = "\n".join(usings) + f"\n\nnamespace Acme.Claims.{pascal(module)};\n\npublic class Type{i} {{}}\n"
            (folder / f"Type{i}.cs").write_text(body, encoding="utf-8")
        return tmp


class PythonWriter(Writer):
    framework, ext = "fastapi", ".py"

    def write(self, tmp, tree):
        root = tmp / "claims"
        for module, deps in tree.items():
            folder = root.joinpath(*module.split("/"))
            folder.mkdir(parents=True, exist_ok=True)
            lines = []
            for dep in deps:
                if dep == FW:
                    lines.append("from fastapi import APIRouter")
                else:
                    lines.append(f"from claims.{dep.replace('/', '.')} import Thing")
            (folder / "__init__.py").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return root


class TypeScriptWriter(Writer):
    framework, ext = "express", ".ts"

    def write(self, tmp, tree):
        root = tmp / "src"
        for module, deps in tree.items():
            folder = root.joinpath(*module.split("/"))
            folder.mkdir(parents=True, exist_ok=True)
            lines = []
            for dep in deps:
                if dep == FW:
                    lines.append("import express from 'express';")
                else:
                    rel = posixpath.relpath(dep, module)
                    lines.append(f"import {{ Thing }} from '{rel if rel.startswith('.') else './' + rel}';")
            (folder / "index.ts").write_text("\n".join(lines) + "\nexport const x = 1;\n", encoding="utf-8")
        return root


class GoWriter(Writer):
    framework, ext = "net/http", ".go"

    def write(self, tmp, tree):
        (tmp / "go.mod").write_text("module example.com/claims\n\ngo 1.23\n", encoding="utf-8")
        for module, deps in tree.items():
            folder = tmp.joinpath(*module.split("/"))
            folder.mkdir(parents=True, exist_ok=True)
            specs = ['\t"net/http"' if d == FW else f'\t"example.com/claims/{d}"' for d in deps]
            block = "import (\n" + "\n".join(specs) + "\n)\n" if specs else ""
            (folder / "x.go").write_text(f"package {module.split('/')[-1]}\n\n{block}", encoding="utf-8")
        return tmp


WRITERS = {
    "java": JavaWriter(),
    "kotlin": KotlinWriter(),
    "csharp": CSharpWriter(),
    "python": PythonWriter(),
    "typescript": TypeScriptWriter(),
    "go": GoWriter(),
}


class TestCheckStyleAllLanguages(unittest.TestCase):
    def findings(self, lang, tree, style):
        with tempfile.TemporaryDirectory() as tmp:
            root = WRITERS[lang].write(Path(tmp), tree)
            files = check_style.read_sources(root)
            self.assertTrue(files, f"{lang}: no files parsed")
            self.assertEqual(files[0].lang, lang, "language auto-detection")
            return check_style.check(files, style)

    def test_valid_trees_pass_in_every_language(self):
        for lang in WRITERS:
            for style, tree in VALID_TREES.items():
                with self.subTest(lang=lang, style=style):
                    self.assertEqual([str(f) for f in self.findings(lang, tree, style)], [])

    def test_each_violation_is_caught_in_every_language(self):
        for lang in WRITERS:
            for style, (module, bad_dep, rule) in VIOLATIONS.items():
                with self.subTest(lang=lang, style=style):
                    tree = {k: list(v) for k, v in VALID_TREES[style].items()}
                    tree[module].append(bad_dep)
                    self.assertIn(rule, [f.rule for f in self.findings(lang, tree, style)])

    def test_detect_identifies_each_style_in_every_language(self):
        for lang in WRITERS:
            for style, tree in VALID_TREES.items():
                with self.subTest(lang=lang, style=style):
                    with tempfile.TemporaryDirectory() as tmp:
                        root = WRITERS[lang].write(Path(tmp), tree)
                        ranking = check_style.detect(check_style.read_sources(root))
                        self.assertEqual(ranking[0][0], style)

    def test_wrong_layout_is_reported(self):
        self.assertEqual(self.findings("python", VALID_TREES["fdd"], "clean")[0].rule, "layout")

    def test_test_files_are_ignored_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = WRITERS["python"].write(Path(tmp), VALID_TREES["ddd"])
            (root / "domain" / "test_claim.py").write_text("from fastapi import APIRouter\n", encoding="utf-8")
            self.assertEqual(check_style.check(check_style.read_sources(root), "ddd"), [])
            with_tests = check_style.read_sources(root, include_tests=True)
            self.assertIn("framework-free", [f.rule for f in check_style.check(with_tests, "ddd")])

    def test_multiline_imports_are_parsed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = WRITERS["python"].write(Path(tmp), VALID_TREES["ddd"])
            (root / "domain" / "__init__.py").write_text(
                "from claims.infra import (\n    Repo,\n    Mapper,\n)\nfrom claims.api import Router\n", encoding="utf-8"
            )
            rules = [f.message for f in check_style.check(check_style.read_sources(root), "ddd")]
            self.assertEqual(len(rules), 3, rules)  # Repo, Mapper (multi-line) and Router (next line)
        with tempfile.TemporaryDirectory() as tmp:
            root = WRITERS["typescript"].write(Path(tmp), VALID_TREES["ddd"])
            (root / "domain" / "index.ts").write_text(
                "import {\n  Repo,\n  Mapper,\n} from '../infra';\nimport type { Router } from '../api/router';\n",
                encoding="utf-8",
            )
            rules = [f.rule for f in check_style.check(check_style.read_sources(root), "ddd")]
            self.assertEqual(rules, ["dependency-direction", "dependency-direction"])

    def test_extra_framework_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = WRITERS["python"].write(Path(tmp), VALID_TREES["ddd"])
            (root / "domain" / "__init__.py").write_text("from pydantic import BaseModel\n", encoding="utf-8")
            files = check_style.read_sources(root)
            self.assertEqual(check_style.check(files, "ddd"), [])
            rules = [f.rule for f in check_style.check(files, "ddd", framework_prefixes=("pydantic",))]
            self.assertIn("framework-free", rules)

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            self.assertEqual(check_style.main([str(tmp / "missing"), "--style", "ddd"]), 2)
            self.assertEqual(check_style.main([str(tmp), "--style", "ddd"]), 2)  # no source files
            root = WRITERS["go"].write(tmp, VALID_TREES["hexagonal"])
            self.assertEqual(check_style.main([str(root), "--style", "hexagonal"]), 0)
            self.assertEqual(check_style.main([str(root), "--style", "clean"]), 1)
            self.assertEqual(check_style.main([str(root), "--detect", "--lang", "go"]), 0)

    def test_style_cards_exist_for_every_checker_style(self):
        for style in check_style.STYLES:
            self.assertTrue((SKILL_DIR / "assets" / "styles" / f"{style}.md").is_file(), style)

    def test_languages_map_lists_every_checker_language(self):
        text = (SKILL_DIR / "assets" / "languages.md").read_text(encoding="utf-8")
        for lang in check_style.EXTENSIONS:
            self.assertIn(f"`{lang}`", text, f"languages.md does not mention --lang {lang}")


if __name__ == "__main__":
    unittest.main()
