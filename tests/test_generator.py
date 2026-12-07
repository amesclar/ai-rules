"""What the canonical generator promises (SCRUM-757).

A copy vendors `generator/rules.py` unchanged and runs it from its own root, so these tests build a
scratch upstream and a scratch consumer in a temporary directory rather than reading this repository's
layout: sync, render, check, the human page per rule file and the per-layer budget are the contract a
consumer receives, and each one is exercised the way a consumer runs it.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "generator"))

import rules  # noqa: E402 - the generator is imported from its own directory

CORE = """\
<!-- rule: git -->
# Git

- **A ticket first.** Every change has a ticket in {tracker}.
- **Branch naming:** `feature/{project_key}-123-<description>`.
"""

PROFILE = """\
<!-- profile: generic -->
<!-- coverage-gates: backend_coverage -->
# Stack profile: generic

## Gates

1. **Test** - `pytest --cov-fail-under={backend_coverage}`.
"""

LOCAL = """\
# This repository

- **A local rule.** It applies here and nowhere else.
"""


class AScratchCopy(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        root = Path(self.workspace.name)
        self.upstream = root / "upstream"
        (self.upstream / "core").mkdir(parents=True)
        (self.upstream / "profiles").mkdir()
        (self.upstream / "core" / "01-git.md").write_text(CORE, encoding="utf-8")
        (self.upstream / "profiles" / "generic.md").write_text(PROFILE, encoding="utf-8")
        (self.upstream / "manifest.json").write_text(
            json.dumps({
                "version": "0.2.9",
                "generator": rules.GENERATOR_VERSION,
                "core": ["01-git.md"],
                "profiles": ["generic"],
                "overridable": [],
                "params": {
                    "project_key": {"type": "string", "required": True},
                    "tracker": {"type": "string", "default": "the issue tracker"},
                    "backend_coverage": {"type": "integer", "min": 80, "default": 85},
                },
            }),
            encoding="utf-8",
        )
        self.consumer = root / "consumer"
        (self.consumer / ".rules" / "local").mkdir(parents=True)
        (self.consumer / ".rules" / "local" / "notes.md").write_text(LOCAL, encoding="utf-8")
        self.config = {
            "upstream": str(self.upstream),
            "ref": "v0.2.9",
            "stack": "generic",
            "params": {"project_key": "SMOKE", "backend_coverage": 100},
            "targets": [{"path": "AGENTS.md", "variant": "rules"}],
            "overrides": [],
        }
        self.write_config(self.config)

    def write_config(self, config: dict) -> None:
        (self.consumer / "rules.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

    def sync(self) -> list[str]:
        return rules.sync(self.consumer)

    def test_sync_renders_the_targets_and_one_human_page_per_rule_file(self) -> None:
        self.sync()
        self.assertTrue((self.consumer / "AGENTS.md").is_file())
        self.assertNotIn("{project_key}", (self.consumer / "AGENTS.md").read_text(encoding="utf-8"))
        pages = sorted((self.consumer / "docs" / "rules").glob("*.md"))
        names = {page.name for page in pages}
        self.assertIn("README.md", names)
        self.assertIn("stack-generic.md", names)
        self.assertIn("local-notes.md", names)
        self.assertIn("core-git.md", names)

    def test_the_copy_checks_green_after_a_sync(self) -> None:
        self.sync()
        problems, _ = rules.check(self.consumer)
        self.assertEqual(problems, [])

    def test_a_stale_human_page_fails_the_check(self) -> None:
        self.sync()
        page = self.consumer / "docs" / "rules" / "local-notes.md"
        self.assertTrue(page.is_file(), sorted(p.name for p in page.parent.glob("*.md")))
        page.write_text(page.read_text(encoding="utf-8") + "\n<!-- stale -->\n", encoding="utf-8")
        problems, _ = rules.check(self.consumer)
        self.assertTrue(problems)
        self.assertIn("docs/rules/local-notes.md", problems[0])

    def test_a_rule_change_moves_both_readings_in_one_render(self) -> None:
        self.sync()
        layer = self.consumer / ".rules" / "local" / "notes.md"
        layer.write_text(LOCAL + "\n- **A second local rule.**\n", encoding="utf-8")
        # The machine copy and the human page are both stale until the one render runs, and both move.
        problems, _ = rules.check(self.consumer)
        self.assertTrue(any("AGENTS.md" in problem for problem in problems))
        self.assertTrue(any("local-notes.md" in problem for problem in problems))
        self.assertEqual(rules.main(["render"], root=self.consumer), 0)
        self.assertIn("A second local rule", (self.consumer / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertIn(
            "A second local rule",
            (self.consumer / "docs" / "rules" / "local-notes.md").read_text(encoding="utf-8"),
        )
        problems, _ = rules.check(self.consumer)
        self.assertEqual(problems, [])

    def test_the_body_budget_is_enforced_and_named(self) -> None:
        self.sync()
        config = {**self.config, "budgets": {"total": 10}}
        self.write_config(config)
        problems, _ = rules.check(self.consumer)
        self.assertTrue(problems)
        self.assertIn("budget", problems[0])

    def test_a_layer_budget_is_enforced_and_named(self) -> None:
        self.sync()
        config = {**self.config, "budgets": {"local": 1}}
        self.write_config(config)
        problems, _ = rules.check(self.consumer)
        self.assertTrue(problems)
        self.assertIn("local", problems[0])

    def _declare_override(self, text: str) -> None:
        manifest_path = self.upstream / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["overridable"] = ["git"]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        core = self.upstream / "core" / "01-git.md"
        self.write_config({
            **self.config,
            "overrides": [{
                "rule": "git",
                "by": "the owner",
                "approved": "2026-12-06",
                "base_sha": hashlib.sha256(core.read_bytes()).hexdigest(),
                "text": text,
            }],
        })

    def test_an_override_fills_the_parameters_it_names(self) -> None:
        core = self.upstream / "core" / "01-git.md"
        text = core.read_text(encoding="utf-8").replace(
            "Every change has a ticket in {tracker}.",
            "Every change has a ticket in {tracker}, filed before the branch.",
        )
        self._declare_override(text)
        self.sync()
        body = (self.consumer / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("filed before the branch", body)
        self.assertIn("a ticket in the issue tracker,", body)
        self.assertNotIn("{tracker}", body)

    def test_an_override_names_itself_in_the_machine_body(self) -> None:
        core = self.upstream / "core" / "01-git.md"
        self._declare_override(core.read_text(encoding="utf-8"))
        self.sync()
        body = (self.consumer / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn(
            "<!-- overridden: git by the owner (2026-12-06) -->",
            body,
            "a replaced rule must say so where the agents read it",
        )

    def test_an_override_keeps_brace_text_it_does_not_name(self) -> None:
        core = self.upstream / "core" / "01-git.md"
        text = core.read_text(encoding="utf-8").replace(
            "Every change has a ticket in {tracker}.",
            "Every change has a ticket in {tracker}, shaped like {\"key\": \"value\"}.",
        )
        self._declare_override(text)
        self.sync()
        body = (self.consumer / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn('{"key": "value"}', body)
        self.assertNotIn("{tracker}", body)

    def test_the_body_names_each_layer_without_a_header_block(self) -> None:
        """One header comment and one short marker per layer, so a copy spends its bytes on rules."""
        self.sync()
        body = (self.consumer / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(body.count("<!-- GENERATED FILE"), 1)
        self.assertIn("<!-- .rules/core/01-git.md -->", body)
        self.assertNotIn("<!-- from ", body)

    def test_a_copy_with_an_older_generator_refuses_to_sync(self) -> None:
        manifest = json.loads((self.upstream / "manifest.json").read_text(encoding="utf-8"))
        manifest["generator"] = "99.0.0"
        (self.upstream / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaises(rules.RulesError) as caught:
            self.sync()
        self.assertIn("generator", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
