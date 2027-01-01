"""Exercise the kit commands in private installations, including their on-disk effects."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zipfile


KIT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


class KitTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.kit = self.home / "kit"
        self.tools = self.kit / "tools"
        self.config = self.tools / "kit_config.local.json"
        self.bin = self.kit / "build/pruned"
        self.root = self.home / ".agents/skills"
        self.ps = self.home / "plugins/pstack/skills"
        self.mt = self.home / "skills/skills/engineering"
        for directory in (self.root, self.ps, self.mt, self.kit / "patches"):
            directory.mkdir(parents=True)
        shutil.copytree(KIT / "tools", self.tools, ignore=shutil.ignore_patterns(
            "__pycache__", "kit_config.local.json", "skill_catalog.json"))
        for filename in ("SKILLS-CN.md", "WORKFLOWS-CN.md", "GETTING-STARTED-CN.md", "PLAYBOOK-CN.md"):
            (self.kit / filename).write_text("# Reference\n", encoding="utf-8")
        self.add_skill("which-skill", "See /leaf.", origin="mine")

    def add_skill(self, name, body="Read this skill.", *, origin="matt", manual=False):
        d = self.root / name
        d.mkdir()
        header = f"---\nname: {name}\ndescription: For {name}.\n"
        if manual:
            header += "disable-model-invocation: true\n"
        (d / "SKILL.md").write_text(header + "---\n" + body + "\n", encoding="utf-8")
        if origin != "other":
            folder = {"pstack": self.ps, "matt": self.mt, "mine": self.kit / "skills"}[origin]
            shutil.copytree(d, folder / name)
        return d

    def cli(self, tool, *args, ok=True):
        env = dict(os.environ, USERPROFILE=str(self.home), HOME=str(self.home),
                   DSH_SKILLS_DIR=str(self.root), DSH_SKILLS_UPSTREAM_ROOT=str(self.home),
                   PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, "-B", f"tools/{tool}.py", *args], cwd=self.kit,
                           env=env, encoding="utf-8", capture_output=True)
        output = p.stdout + p.stderr
        self.assertNotIn("Traceback", output)
        self.assertEqual(p.returncode == 0, ok, output)
        return output


class DependencyTests(KitTest):
    def test_entry_visibility_and_explicit_references_only(self):
        for name in ("how", "why", "teach", "leaf", "other"):
            self.add_skill(name)
        d = self.add_skill("speaker", "Explain how and why we teach. Run /leaf.", manual=True)
        (d / "A.md").write_text("Use [other](../other/SKILL.md).", encoding="utf-8")
        (d / "SKILLS-CN.md").write_text("Run /how or /why.", encoding="utf-8")
        write_json(d / "skill_catalog.json", [{"n": "teach"}])
        self.add_skill("ask-matt", "Look up /leaf.")
        self.add_skill("poteto-help", "Choose /leaf.", origin="pstack")
        rows = {r["name"]: r for r in json.loads(self.cli("skill_deps", "--json"))}
        with self.subTest("visibility"):
            self.assertFalse(rows["speaker"]["in_context"])
        with self.subTest("references"):
            self.assertEqual(rows["speaker"]["references"], ["leaf", "other"])
        with self.subTest("navigation"):
            self.assertEqual(rows["leaf"]["referenced_by"], ["speaker"])
        self.assertFalse((self.kit / "build").exists())

    def test_explicit_skill_calls_respect_installed_names(self):
        for name in ("how", "why", "tdd", "poteto-tdd"):
            self.add_skill(name)
        self.add_skill("steps", 'Call the Skill tool with "tdd".')
        self.add_skill("review", "Run `how` and **why**. See the **poteto-tdd** skill.")
        rows = {r["name"]: r for r in json.loads(self.cli("skill_deps", "--json"))}
        self.assertEqual(rows["steps"]["references"], ["tdd"])
        self.assertEqual(rows["review"]["references"], ["how", "poteto-tdd", "why"])


class PruneTests(KitTest):
    def setUp(self):
        super().setUp()
        self.options = self.tools / "optional_skills.json"
        self.optional("middle", "leaf")

    def optional(self, *names):
        write_json(self.options, {
            "groups": {"default": {"optional": [{"name": n} for n in names]}},
            "protected": [{"name": "which-skill"}],
        })

    def test_current_survivors_protect_transitive_dependencies(self):
        self.add_skill("keep", "Use /middle.")
        self.add_skill("middle", "Use /leaf.")
        self.add_skill("leaf")
        for stale in ([], [{"name": "middle", "referenced_by": ["keep"]},
                           {"name": "leaf", "referenced_by": ["middle"]}]):
            with self.subTest(cache=stale):
                write_json(self.kit / "build/deps.json", stale)
                out = self.cli("prune_skills")
                self.assertIn("would remove 0", out)
                self.assertIn("keep", out)
                self.assertFalse(self.config.exists())
                self.assertFalse(self.bin.exists())

    def test_closed_cycle_and_offline_restore_preserve_local_changes(self):
        self.add_skill("middle", "Use /leaf.")
        d = self.add_skill("leaf", "Use /middle.")
        self.add_skill("helper", origin="pstack")
        self.cli("install_skills")
        (d / "local.txt").write_text("mine")
        write_json(self.config, {"renames": {}, "pruned": ["past"]})
        self.cli("prune_skills", "--apply")
        self.assertFalse(d.exists())
        self.assertEqual(json.loads(self.config.read_bytes()),
                         {"renames": {}, "pruned": ["leaf", "middle", "past"]})
        self.cli("build_catalog", "--check")
        self.mt.rename(self.home / "offline")
        self.cli("prune_skills", "--restore", "leaf", "middle")
        self.assertEqual((d / "local.txt").read_text(), "mine")
        self.assertFalse((self.bin / "leaf").exists())
        self.assertEqual(json.loads(self.config.read_bytes())["pruned"], ["past"])
        self.cli("build_catalog", "--check")

    def test_private_namesake_cancels_entire_batch(self):
        leaf = self.add_skill("leaf")
        private = self.add_skill("middle") / "private.txt"
        private.write_text("mine")
        self.assertIn("middle", self.cli("prune_skills", "--apply", ok=False))
        self.assertEqual(private.read_text(), "mine")
        self.assertTrue((leaf / "SKILL.md").is_file())
        self.assertFalse(self.bin.exists())
        self.assertFalse(self.config.exists())
        self.cli("prune_skills", "--apply", "--only", "leaf")
        self.assertTrue((self.bin / "leaf/SKILL.md").is_file())

    def test_force_does_not_trust_baseline_from_another_installation(self):
        private = self.add_skill("middle") / "SKILL.md"
        private.write_text("Private.")
        write_json(self.kit / "build/install-state.json", {
            "root": str(self.home / "elsewhere"),
            "skills": {"middle": {"source": "matt", "hash": "a" * 64}},
        })
        self.assertIn("middle", self.cli("prune_skills", "--apply", "--force", ok=False))
        self.assertEqual(private.read_text(), "Private.")
        self.assertFalse(self.bin.exists())
        self.assertFalse(self.config.exists())

    def test_bin_collision_keeps_both_copies_and_cancels_batch(self):
        self.add_skill("middle")
        self.add_skill("leaf")
        old = self.bin / "leaf/SKILL.md"
        old.parent.mkdir(parents=True)
        old.write_text("old")
        self.cli("prune_skills", "--apply", ok=False)
        self.assertTrue((self.root / "middle/SKILL.md").exists())
        self.assertEqual(old.read_text(), "old")
        self.assertFalse(self.config.exists())

    def test_refuse_untracked_restore_and_unsafe_name(self):
        d = self.add_skill("middle")
        d.rename(self.home / "hidden")
        write_json(self.config, {"pruned": ["leaf"]})
        for name in ("middle", "..", "../outside"):
            with self.subTest(name=name):
                self.cli("prune_skills", "--restore", name, ok=False)
                self.assertFalse(d.exists())
                self.assertEqual(json.loads(self.config.read_bytes()), {"pruned": ["leaf"]})

    def test_external_and_empty_selection_are_safe(self):
        self.add_skill("leaf", origin="other")
        self.add_skill("middle")
        self.cli("prune_skills", "--apply", "--only", ok=False)
        self.cli("prune_skills", "--force", "--apply", "--only", "leaf", ok=False)
        self.assertTrue((self.root / "leaf/SKILL.md").is_file())
        self.assertTrue((self.root / "middle/SKILL.md").is_file())

    def test_rebuild_missing_bin_from_renamed_source(self):
        self.add_skill("teach", "Pstack.", origin="pstack")
        write_json(self.config, {"pruned": ["poteto-teach"]})
        self.cli("prune_skills", "--restore", "poteto-teach")
        self.assertIn("name: poteto-teach", (self.root / "poteto-teach/SKILL.md").read_text())
        self.assertEqual(json.loads(self.config.read_bytes())["pruned"], [])

    def test_bulk_groups_leave_intentional_tools_alone(self):
        shutil.copyfile(KIT / "tools/optional_skills.json", self.options)
        for name in ("poteto-mode", "grill-me", "show-me-your-work"):
            self.add_skill(name)
        out = self.cli("prune_skills", "--group", "default", "cursor-only")
        self.assertIn("would remove 0", out)
        self.assertIn("would remove 1", self.cli("prune_skills", "--only", "grill-me"))


class ExportTests(KitTest):
    def test_missing_upstream_stops_default_but_all_works_offline(self):
        self.add_skill("teach")
        self.add_skill("helper", origin="pstack")
        self.ps.rename(self.home / "offline")
        self.assertIn("DSH_SKILLS_UPSTREAM_ROOT", self.cli("export_snapshot", ok=False))
        self.assertFalse((self.kit / "build/snapshot").exists())
        self.cli("export_snapshot", "--all")
        self.assertTrue((self.kit / "build/snapshot/skills/helper/SKILL.md").is_file())

    def test_private_namesake_preserves_existing_snapshot_and_zip(self):
        self.add_skill("helper", origin="pstack")
        d = self.add_skill("teach")
        self.cli("export_snapshot", "--zip")
        snapshot = self.kit / "build/snapshot"
        archive = next(snapshot.parent.glob("*.zip"))
        original = archive.read_bytes()
        (d / "private.txt").write_text("mine")
        self.assertIn("teach", self.cli("export_snapshot", "--zip", ok=False))
        self.assertEqual(archive.read_bytes(), original)
        self.assertFalse((snapshot / "skills/teach/private.txt").exists())

    def test_local_edits_require_explicit_all_even_with_baseline(self):
        self.add_skill("helper", origin="pstack")
        d = self.add_skill("teach")
        self.cli("install_skills")
        (d / "private.txt").write_text("mine")
        self.assertIn("teach", self.cli("export_snapshot", ok=False))
        self.assertFalse((self.kit / "build/snapshot").exists())
        self.cli("export_snapshot", "--all")
        self.assertEqual((self.kit / "build/snapshot/skills/teach/private.txt").read_text(), "mine")

    def test_default_snapshot_excludes_external_data_and_rebuilds_bundle(self):
        self.add_skill("mine-too", origin="mine")
        self.add_skill("outside", "Private.", origin="other")
        self.add_skill("teach")
        route = self.add_skill("route", "Use /tdd.", origin="pstack") / "SKILL.md"
        route.write_text(route.read_text().replace("/tdd", "/poteto-tdd"))
        self.cli("build_catalog")
        catalog = self.root / "which-skill/skill_catalog.json"
        original = catalog.read_bytes()
        snapshot = self.kit / "build/snapshot"
        self.cli("export_snapshot", "--all")
        self.assertTrue((snapshot / "skills/outside/SKILL.md").is_file())
        self.cli("export_snapshot", "--zip")
        self.assertFalse((snapshot / "skills/outside").exists())
        self.assertEqual(catalog.read_bytes(), original)
        with zipfile.ZipFile(next((self.kit / "build").glob("*.zip"))) as z:
            manifest = json.loads(z.read("snapshot/manifest.json"))
            self.assertNotIn("machine_skills_dir", manifest)
            self.assertNotIn(str(self.home), str(manifest))
            rows = json.loads(z.read("snapshot/skills/which-skill/skill_catalog.json"))
            self.assertEqual({r["n"] for r in rows}, {"mine-too", "teach", "which-skill", "route"})
            self.assertEqual({r["name"] for r in manifest["skills"]}, {r["n"] for r in rows})
            self.assertFalse(any("outside" in name for name in z.namelist()))
            for guide in ("GETTING-STARTED-CN.md", "PLAYBOOK-CN.md"):
                self.assertEqual(z.read("snapshot/" + guide), (self.kit / guide).read_bytes())
            self.assertEqual(z.read("snapshot/skills/which-skill/SKILLS-CN.md"),
                             (self.kit / "SKILLS-CN.md").read_bytes())


class VerifyTests(KitTest):
    def test_verify_shows_drift_in_alias_and_missing_bundle_without_repair(self):
        self.add_skill("teach")
        (self.ps / "teach").mkdir()
        (self.ps / "teach/SKILL.md").write_text(
            "---\nname: teach\ndescription: Teach.\ndisable-model-invocation: true\n---\nUse /tdd.\n")
        self.add_skill("poteto-teach", "Use /tdd.", origin="other", manual=True)
        self.add_skill("unrelated", "Fragment", origin="other")
        output = self.cli("verify_kit", ok=False)
        self.assertIn("[FAIL]", output)
        self.assertIn("poteto-teach/SKILL.md", output)
        self.assertIn("skill_catalog.json", output)
        self.assertIn("SKILLS-CN.md", output)
        self.assertIn("unrelated", output)
        self.assertFalse((self.kit / "build").exists())
        self.assertFalse((self.root / "which-skill/skill_catalog.json").exists())

    def test_missing_sources_are_actionable(self):
        self.ps.rmdir()
        output = self.cli("verify_kit", ok=False)
        self.assertIn("DSH_SKILLS_UPSTREAM_ROOT", output)
        self.assertIn("RESULT: FAIL", output)
