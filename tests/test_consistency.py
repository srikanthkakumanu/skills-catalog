#!/usr/bin/env python3
"""
Cross-reference consistency checks for the catalog: skill naming, path references,
directive references, and the "Java version is asked, never hardcoded" rule.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = REPO_ROOT / "registry.json"
SKILLS_DIR = REPO_ROOT / "skills"
TECH_STACK_SKILL = SKILLS_DIR / "tech-stack" / "SKILL.md"

# Files whose Java guidance must not pin a version. Session notes are historical and excluded.
JAVA_PIN_PATTERNS = [
    re.compile(r"JavaLanguageVersion\.of\(\d+\)"),
    re.compile(r"Java \d+ only", re.IGNORECASE),
]

# Every skill that writes or explains Java must carry the detect-then-ask rule.
JAVA_SKILLS = [
    "tech-stack",
    "implementation-guide",
    "design-style",
    "poc",
    "teach-me",
    "tutorial-author",
    "rest-api",
    "persistence",
    "security",
    "architecture-patterns",
    "messaging",
    "testing",
    "observability",
    "batch",
    "ai-integration",
    "resilience",
    "configuration",
    "deployment",
    "reactive",
]


def frontmatter_name(skill_md: Path) -> str | None:
    match = re.search(r"^---\n(.*?)\n---", skill_md.read_text(encoding="utf-8"), re.DOTALL)
    if not match:
        return None
    name = re.search(r"^name:\s*(\S+)\s*$", match.group(1), re.MULTILINE)
    return name.group(1) if name else None


def markdown_files() -> list[Path]:
    return [REPO_ROOT / "README.md", *SKILLS_DIR.rglob("*.md")]


class TestCatalogConsistency(unittest.TestCase):
    def setUp(self):
        with open(REGISTRY_PATH, encoding="utf-8") as f:
            self.registry = json.load(f)

    def test_registry_name_matches_folder_and_frontmatter(self):
        for skill in self.registry["skills"]:
            name = skill["name"]
            folder = Path(skill["path"]).name
            self.assertEqual(name, folder, f"registry name '{name}' != folder '{folder}'")
            fm = frontmatter_name(REPO_ROOT / skill["path"] / skill["entrypoint"])
            self.assertEqual(name, fm, f"registry name '{name}' != SKILL.md frontmatter name '{fm}'")

    def test_every_skill_folder_is_registered(self):
        registered = {Path(s["path"]).name for s in self.registry["skills"]}
        on_disk = {p.parent.name for p in SKILLS_DIR.glob("*/SKILL.md")}
        self.assertEqual(on_disk - registered, set(), "skill folders missing from registry.json")

    def test_skill_path_references_exist(self):
        ref = re.compile(r"`skills/([a-z0-9-]+)/")
        for md in markdown_files():
            for target in ref.findall(md.read_text(encoding="utf-8")):
                self.assertTrue(
                    (SKILLS_DIR / target).is_dir(),
                    f"{md.relative_to(REPO_ROOT)} references missing `skills/{target}/`",
                )

    def test_tech_stack_directive_references_exist(self):
        text = TECH_STACK_SKILL.read_text(encoding="utf-8")
        directives_block = text.split("## Process", 1)[0]
        defined = {int(n) for n in re.findall(r"^(\d+)\. ", directives_block, re.MULTILINE)}
        sources = [
            *(SKILLS_DIR / "tech-stack" / "stacks").glob("*.md"),
            SKILLS_DIR / "tech-stack" / "README.md",
            SKILLS_DIR / "tech-stack" / "SKILL.md",
            SKILLS_DIR / "implementation-guide" / "README.md",
        ]
        cite = re.compile(r"Directive (\d+)")
        for src in sources:
            for n in cite.findall(src.read_text(encoding="utf-8")):
                self.assertIn(
                    int(n), defined, f"{src.relative_to(REPO_ROOT)} cites missing tech-stack Directive {n}"
                )

    def test_no_hardcoded_java_version(self):
        for path in SKILLS_DIR.rglob("*"):
            if path.suffix not in {".md", ".gradle", ".java", ".yaml", ".yml"} or not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            for pattern in JAVA_PIN_PATTERNS:
                match = pattern.search(text)
                self.assertIsNone(
                    match,
                    f"{path.relative_to(REPO_ROOT)} pins a Java version ('{match.group(0) if match else ''}'); "
                    "use the project-confirmed version instead",
                )

    def test_design_style_topics_resolve(self):
        """Every architecture-patterns topic named in implementation-guide's style mapping exists,
        and every style card names a topic that exists."""
        topics_dir = SKILLS_DIR / "architecture-patterns"
        mapping = (SKILLS_DIR / "implementation-guide" / "SKILL.md").read_text(encoding="utf-8")
        line = next(row for row in mapping.splitlines() if row.startswith("10. **Design style"))
        for topic in re.findall(r"→ ([a-z-]+)(?: \+ ([a-z-]+))?", line):
            for name in filter(None, topic):
                if name == "that":
                    continue
                self.assertTrue((topics_dir / name / "SKILL.md").is_file(), f"missing topic {name}")
        for card in (SKILLS_DIR / "design-style" / "assets" / "styles").glob("*.md"):
            for name in re.findall(r"`architecture-patterns/([a-z-]+)`", card.read_text(encoding="utf-8")):
                self.assertTrue((topics_dir / name / "SKILL.md").is_file(), f"{card.name} cites missing {name}")

    def test_java_skills_ask_for_version(self):
        for name in JAVA_SKILLS:
            text = (SKILLS_DIR / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertRegex(
                text, r"Detected Java `<N>`", f"skills/{name}/SKILL.md lacks the detect-then-ask Java version rule"
            )


if __name__ == "__main__":
    unittest.main()
