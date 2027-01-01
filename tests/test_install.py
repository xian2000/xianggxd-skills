"""Offline CLI tests. Both home and the install location live under a temporary directory."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KIT = Path(__file__).resolve().parents[1]


def skill(folder, body="Body."):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "SKILL.md"
    path.write_text(f"---\nname: {folder.name}\ndescription: Test.\n---\n{body}\n", encoding="utf-8")
    return path


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = base = Path(temp.name)
        self.kit = base / "kit"
        self.ps = base / "plugins/pstack/skills"
        self.mt = base / "skills/skills"
        self.root = base / "target"
        self.home = base / "home"
        self.home.mkdir()
        self.tools = self.kit / "tools"
        shutil.copytree(KIT / "tools", self.tools, ignore=shutil.ignore_patterns(
            "__pycache__", "kit_config.local.json", "skill_catalog.json"))
        skill(self.ps / "tdd", "Pstack.")
        skill(self.mt / "engineering/tdd", "Matt.")
        skill(self.kit / "skills/own")

    def env(self):
        return dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                    DSH_SKILLS_DIR=str(self.root), DSH_SKILLS_UPSTREAM_ROOT=str(self.base),
                    PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", GIT_ALLOW_PROTOCOL="file",
                    GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
                    GIT_AUTHOR_EMAIL="test@example.org", GIT_COMMITTER_EMAIL="test@example.org")

    def cli(self, cmd, *args, rc=0):
        p = subprocess.run([sys.executable, "-B", f"tools/{cmd}.py", *args],
                           cwd=self.kit, capture_output=True, encoding="utf-8", env=self.env())
        self.assertEqual(p.returncode, rc, p.stdout + p.stderr)
        return json.loads(p.stdout)

    def test_plan_keeps_pstack_alias(self):
        self.root = self.home / ".agents/skills"
        self.root.mkdir(parents=True)
        plan = self.cli("plan_install", "--json")
        self.assertEqual(plan["pstack"]["to_install"], [{"upstream": "tdd", "install_as": "poteto-tdd"}])

    def test_manual_policy_is_installed_only_for_managed_manual_skills(self):
        md = self.ps / "tdd/SKILL.md"
        md.write_text(md.read_text().replace("description:", "disable-model-invocation: true\ndescription:"))
        original = md.read_bytes()
        external = skill(self.root / "outside", "Private.")
        self.cli("install_skills")
        policy = self.root / "poteto-tdd/agents/openai.yaml"
        self.assertEqual(policy.read_text(), "policy:\n  allow_implicit_invocation: false\n")
        self.assertEqual(original, md.read_bytes())
        self.assertFalse((md.parent / "agents").exists())
        self.assertFalse((external.parent / "agents").exists())
        self.assertFalse((self.root / "tdd/agents").exists())
        self.assertFalse(self.update("--accept-updates")["updated"])
        policy.write_text("# my policy\n")
        result = self.update("--accept-updates", rc=1)
        self.assertEqual(result["pending_review"][0]["reason"], "local")
        self.assertEqual(policy.read_text(), "# my policy\n")

    def test_existing_upstream_policy_is_preserved_and_conflicts_stop_updates(self):
        source = self.mt / "engineering/tdd"
        md = source / "SKILL.md"
        md.write_text(md.read_text().replace("description:", "disable-model-invocation: on\ndescription:"))
        policy = source / "agents/openai.yaml"
        policy.parent.mkdir()
        raw = b"interface:\n  display_name: TDD\npolicy:\n  allow_implicit_invocation: false\n"
        policy.write_bytes(raw)
        self.cli("install_skills")
        installed = self.root / "tdd/agents/openai.yaml"
        self.assertEqual(installed.read_bytes(), raw)
        policy.write_bytes(raw.replace(b"false", b"true"))
        report = self.update("--accept-updates", rc=1)
        self.assertIn("openai.yaml", report["errors"][0])
        self.assertEqual(installed.read_bytes(), raw)

    def test_auto_dsh_skill_rejects_manual_or_ambiguous_codex_policy_before_replacement(self):
        self.cli("install_skills")
        policy = self.mt / "engineering/tdd/agents/openai.yaml"
        policy.parent.mkdir()
        for body in ("policy:\n  allow_implicit_invocation: false\n",
                     "policy:\n  nested:\n    allow_implicit_invocation: true\n",
                     "policy:\n  allow_implicit_invocation: true\npolicy:\n  allow_implicit_invocation: false\n"):
            with self.subTest(body=body):
                policy.write_text(body)
                report = self.update("--accept-updates", rc=1)
                self.assertIn("openai.yaml", report["errors"][0])
                self.assertFalse((self.root / "tdd/agents").exists())

    def test_role_guides_follow_their_consumers_without_registering_agents(self):
        agents = self.ps.parent / "agents"
        agents.mkdir()
        roles = {"poteto-mode": "poteto-agent", "no-comments": "comment-sicko"}
        for name, role in roles.items():
            skill(self.ps / name)
            (agents / f"{role}.md").write_text(f"Read {role}.\n", encoding="utf-8")
        self.cli("install_skills")
        for name, role in roles.items():
            guide = f"references/{role}.md"
            installed = self.root / name
            self.assertEqual((installed / guide).read_bytes(), (agents / f"{role}.md").read_bytes())
            self.assertIn(guide, (installed / "SKILL.md").read_text(encoding="utf-8"))
            self.assertNotIn(guide, (self.ps / name / "SKILL.md").read_text(encoding="utf-8"))
        self.assertFalse((self.root / "poteto-agent").exists())
        (agents / "poteto-agent.md").write_text("Revised instructions.\n")
        self.assertEqual(self.update("--accept-updates")["updated"], ["poteto-mode"])
        (agents / "poteto-agent.md").unlink()
        report = self.update("--accept-updates", rc=1)
        self.assertIn("poteto-agent.md", report["errors"][0])
        self.assertIn("Revised", (self.root / "poteto-mode/references/poteto-agent.md").read_text())

    def test_own_only_offline_refreshes_catalog_after_install_but_not_preview(self):
        self.ps.rename(self.base / "no-pstack")
        self.mt.rename(self.base / "no-matt")
        skill(self.kit / "skills/which-skill")
        handbook = self.kit / "SKILLS-CN.md"
        handbook.write_text("Guide", encoding="utf-8")
        expected = {"own", "which-skill"}
        self.assertEqual(set(self.cli("install_kit_skills", "--dry-run")["installed"]), expected)
        self.assertFalse(self.root.exists())
        self.assertFalse((self.kit / "build").exists())
        self.assertEqual(set(self.cli("install_kit_skills")["installed"]), expected)
        ws = self.root / "which-skill"
        catalog = ws / "skill_catalog.json"
        rows = json.loads(catalog.read_text(encoding="utf-8"))
        self.assertEqual({r["n"] for r in rows}, expected)
        handbook.write_text("Updated", encoding="utf-8")
        self.cli("install_kit_skills", "--dry-run")
        self.assertEqual((ws / "SKILLS-CN.md").read_text(encoding="utf-8"), "Guide")
        self.assertFalse(self.cli("install_kit_skills")["updated"])
        self.assertEqual((ws / "SKILLS-CN.md").read_text(encoding="utf-8"), "Updated")
        self.assertFalse(any(self.home.iterdir()))

    def test_own_only_updates_clean_copies_and_requires_force_for_local_edits(self):
        self.assertEqual(self.cli("install_kit_skills")["installed"], ["own"])
        self.assertEqual({p.name for p in self.root.iterdir()}, {"own"})
        skill(self.kit / "skills/own", "Revised.")
        self.assertEqual(self.cli("install_kit_skills")["updated"], ["own"])
        local = skill(self.root / "own", "Private.")
        report = self.cli("install_kit_skills", rc=1)
        self.assertEqual(report["pending_review"][0]["reason"], "local")
        self.assertIn("Private.", local.read_text(encoding="utf-8"))
        self.assertTrue(self.cli("install_kit_skills", "--force", "tdd", rc=1)["errors"])
        self.assertEqual(self.cli("install_kit_skills", "--force", "own")["updated"], ["own"])
        self.assertIn("Revised.", local.read_text(encoding="utf-8"))
        backups = (self.kit / "build/backup").rglob("SKILL.md")
        self.assertTrue(any("Private." in p.read_text(encoding="utf-8") for p in backups))

    def test_full_install_refreshes_only_an_uncontested_which_skill(self):
        skill(self.kit / "skills/which-skill")
        (self.kit / "SKILLS-CN.md").write_text("Guide", encoding="utf-8")
        self.cli("install_skills")
        ws = self.root / "which-skill"
        catalog = ws / "skill_catalog.json"
        original = catalog.read_bytes()
        skill(ws, "Private.")
        skill(self.mt / "extra")
        self.update("--accept-updates", rc=1)
        self.assertEqual(catalog.read_bytes(), original)
        self.update("--force", "which-skill")
        self.assertIn("extra", {row["n"] for row in json.loads(catalog.read_bytes())})

    def test_plan_covers_all_sources_before_first_install(self):
        skill(self.mt / "misc/scaffold-exercises")
        skill(self.mt / "deprecated/old")
        skill(self.mt / "engineering/pruned")
        (self.tools / "kit_config.local.json").write_text('{"pruned":["pruned"]}', encoding="utf-8")
        plan = self.cli("plan_install", "--json")
        names = {item["install_as"] for source in plan.values() for item in source["to_install"]}
        self.assertEqual(names, {"poteto-tdd", "tdd", "own"})
        self.assertFalse(self.root.exists())
        self.assertFalse((self.kit / "build").exists())

    def test_install_rewrites_only_pstack_routes_and_patches_before_copy(self):
        skill(self.ps / "teach")
        skill(self.ps / "help", "Use /tdd. See ../teach/SKILL.md. We teach a lesson.")
        skill(self.mt / "engineering/teach", "Use /tdd.")
        refs = self.ps / "help/references"
        refs.mkdir()
        (refs / "intro.md").write_text("Invoke **tdd**.", encoding="utf-8")
        patch = self.kit / "patches/fix.patch"
        patch.parent.mkdir()
        patch.write_bytes(b"--- a/help/SKILL.md\n+++ b/help/SKILL.md\n@@ -4,2 +4,2 @@\n ---\n"
                          b"-Use /tdd. See ../teach/SKILL.md. We teach a lesson.\n"
                          b"+Use /tdd. See ../teach/SKILL.md. We teach a lesson. Patched.\n")
        expected = {"tdd", "poteto-tdd", "teach", "poteto-teach", "help", "own"}
        report = self.cli("install_skills", "--dry-run")
        self.assertEqual(set(report["installed"]), expected)
        self.assertFalse(self.root.exists())
        self.assertFalse((self.kit / "build").exists())
        self.cli("install_skills")
        self.assertEqual({p.name for p in self.root.iterdir()}, expected)
        for name in expected:
            self.assertIn(f"name: {name}\n", (self.root / name / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("Use /tdd.", (self.root / "teach/SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("Use /poteto-tdd. See ../poteto-teach/SKILL.md. We teach a lesson. Patched.",
                      (self.root / "help/SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual((self.root / "help/references/intro.md").read_text(encoding="utf-8"),
                         "Invoke **poteto-tdd**.")
        self.assertFalse(any(self.home.iterdir()))

    def update(self, *args, rc=0):
        report = self.cli("update_skills", "--no-fetch", *args, rc=rc)
        self.assertEqual(json.loads((self.kit / "build/update-report.json").read_text(encoding="utf-8")), report)
        return report

    def git(self, repo, *args):
        return subprocess.check_output(["git", *args], cwd=repo, env=self.env(),
                                       stderr=subprocess.PIPE, encoding="utf-8").strip()

    def local_upstreams(self):
        for repo in (self.base / "plugins", self.base / "skills"):
            self.git(repo, "init", "-b", "main")
            self.git(repo, "add", ".")
            self.git(repo, "commit", "-m", "fixture")
            remote = self.base / (repo.name + ".git")
            self.git(repo, "clone", "--bare", ".", str(remote))
            self.git(repo, "remote", "add", "origin", str(remote))
            self.git(repo, "fetch", "origin")

    def test_checks_both_upstreams_before_pulling_and_allows_detached_offline(self):
        self.local_upstreams()
        repo = self.base / "skills"
        self.git(repo, "switch", "--detach")
        report = self.cli("update_skills", rc=1)
        self.assertFalse(report["fetched"])
        self.assertIn("main", report["errors"][0])
        self.assertFalse(self.root.exists())
        self.assertIn("tdd", self.update()["installed"])

    def test_untracked_and_ignored_skill_files_block_both_pulls(self):
        self.local_upstreams()
        repo = self.base / "skills"
        self.git(repo, "config", "status.showUntrackedFiles", "no")
        private = self.mt / "engineering/tdd/private.txt"
        private.write_text("Personal notes", encoding="utf-8")
        for ignored in (False, True):
            with self.subTest(ignored=ignored):
                if ignored:
                    (repo / ".git/info/exclude").write_text("private.txt\n", encoding="utf-8")
                report = self.cli("update_skills", rc=1)
                self.assertFalse(report["fetched"])
                self.assertIn("matt", report["errors"][0])
                self.assertFalse(self.root.exists())

    def test_clean_pull_installs_only_content_matching_origin_main(self):
        self.local_upstreams()
        self.assertEqual(len(self.cli("update_skills")["fetched"]), 2)
        repo = self.base / "plugins"
        skill(self.ps / "tdd", "Unpublished.")
        self.git(repo, "commit", "-am", "private fixture")
        report = self.cli("update_skills", "--accept-updates", rc=1)
        self.assertTrue(report["errors"])
        installed = self.root / "poteto-tdd/SKILL.md"
        self.assertIn("Pstack.", installed.read_text(encoding="utf-8"))

    def test_ignored_role_files_block_daily_update(self):
        self.local_upstreams()
        repo = self.base / "plugins"
        (repo / ".git/info/exclude").write_text("poteto-agent.md\n")
        agents = self.ps.parent / "agents"
        agents.mkdir()
        (agents / "poteto-agent.md").write_text("Private draft.")
        report = self.cli("update_skills", rc=1)
        self.assertFalse(report["fetched"])
        self.assertIn("pstack", report["errors"][0])
        self.assertFalse(self.root.exists())

    def test_removed_upstream_only_reports_managed_copies_still_installed(self):
        skill(self.ps / "teach")
        skill(self.root / "outside")
        self.cli("install_skills")
        (self.ps / "teach").rename(self.base / "removed")
        self.assertEqual(self.update(rc=1)["removed_upstream"], ["poteto-teach"])
        self.assertTrue((self.root / "poteto-teach/SKILL.md").exists())
        (self.root / "poteto-teach").rename(self.base / "archived")
        self.assertFalse(self.update()["removed_upstream"])
        skill(self.root / "poteto-teach", "Now external.")
        self.assertFalse(self.update()["removed_upstream"])

    def test_body_scan_checks_installed_managed_skills_only(self):
        skill(self.root / "outside", "Fragment")
        skill(self.ps / "tdd", "Unfinished")
        flagged = self.update(rc=1)["body_scan_flagged"]
        self.assertEqual(len(flagged), 1)
        self.assertIn("poteto-tdd", flagged[0])
        self.assertIn("TINY", flagged[0])
        skill(self.ps / "tdd", "Complete.")
        self.assertFalse(self.update("--accept-updates")["body_scan_flagged"])

    def test_empty_and_missing_sources_block_every_install(self):
        (self.mt / "engineering").rename(self.base / "offline")
        for kind in ("empty", "missing"):
            with self.subTest(kind=kind):
                if kind == "missing":
                    self.mt.rmdir()
                report = self.update("--accept-updates", rc=1)
                self.assertIn("DSH_SKILLS_UPSTREAM_ROOT", report["errors"][0])
                self.assertFalse(report["installed"])
                self.assertFalse(self.root.exists())
                self.assertFalse((self.kit / "build/install-state.json").exists())

    def test_patch_conflicts_leave_installed_files_even_with_force(self):
        self.cli("install_skills")
        old = (self.root / "poteto-tdd/SKILL.md").read_bytes()
        skill(self.ps / "tdd", "Pstack changed.")
        patch = self.kit / "patches/fix.patch"
        patch.parent.mkdir()
        patch.write_bytes(b"--- a/poteto-tdd/SKILL.md\n+++ b/poteto-tdd/SKILL.md\n"
                          b"@@ -4,2 +4,2 @@\n ---\n-Pstack.\n+Fixed.\n")
        self.assertEqual(self.cli("install_skills", "--dry-run", rc=1)["conflicts"], ["fix.patch"])
        skill(self.mt / "engineering/new")
        report = self.update("--force", "poteto-tdd", rc=1)
        self.assertEqual(report["conflicts"], ["fix.patch"])
        self.assertEqual(report["patches"][0]["status"], "CONFLICT")
        self.assertFalse(report["errors"])
        self.assertEqual(report["installed"], ["new"])
        self.assertEqual((self.root / "poteto-tdd/SKILL.md").read_bytes(), old)
        self.assertFalse((self.kit / "build/backup").exists())
        skill(self.ps / "tdd", "Fixed.")
        self.assertEqual(self.update("--accept-updates")["patches"][0]["status"], "already-applied")

    def test_only_pstack_explicit_references_use_aliases(self):
        body = 'Call the Skill tool with "tdd". Use $teach. We teach tdd.\nskill: teach'
        skill(self.ps / "example", body)
        skill(self.mt / "engineering/lesson", body)
        self.cli("install_skills")
        converted = (self.root / "example/SKILL.md").read_text(encoding="utf-8")
        self.assertIn('Call the Skill tool with "poteto-tdd". Use $poteto-teach. We teach tdd.\n'
                      'skill: poteto-teach', converted)
        self.assertIn(body, (self.root / "lesson/SKILL.md").read_text(encoding="utf-8"))

    def test_help_resolves_pstack_readme_and_docs_links_only(self):
        body = ("[README](../../README.md) [Guide](../../docs/guide/setup.md#here) "
                "[TDD](../tdd/SKILL.md) [Intro](references/intro.md) See ../../README.md.")
        skill(self.ps / "poteto-help", body)
        skill(self.ps / "other", "[README](../../README.md)")
        self.cli("install_skills")
        text = (self.root / "poteto-help/SKILL.md").read_text(encoding="utf-8")
        base = "https://github.com/cursor/plugins/blob/main/pstack/"
        self.assertIn(f"[README]({base}README.md) [Guide]({base}docs/guide/setup.md#here) "
                      "[TDD](../poteto-tdd/SKILL.md) [Intro](references/intro.md) See ../../README.md.", text)
        self.assertIn("[README](../../README.md)", (self.root / "other/SKILL.md").read_text(encoding="utf-8"))

    def test_line_endings_are_preserved_and_text_only_crlf_diffs_are_ignored(self):
        raw = (self.ps / "tdd/SKILL.md").read_bytes().replace(b"\r\n", b"\n")
        (self.ps / "tdd/SKILL.md").write_bytes(raw.replace(b"\n", b"\r\n"))
        (self.ps / "tdd/data.bin").write_bytes(b"\x00\r\n")
        self.cli("install_skills")
        installed = self.root / "poteto-tdd"
        self.assertEqual((installed / "SKILL.md").read_bytes(),
                         raw.replace(b"name: tdd", b"name: poteto-tdd").replace(b"\n", b"\r\n"))
        (self.ps / "tdd/SKILL.md").write_bytes(raw)
        self.assertFalse(self.update()["pending_review"])
        (installed / "data.bin").write_bytes(b"\x00\n")
        report = self.update("--accept-updates", rc=1)
        self.assertEqual(report["pending_review"][0]["reason"], "local")

    def test_force_replaces_only_named_installed_skills_and_backs_up_each(self):
        for name in ("tdd", "poteto-tdd", "own"):
            skill(self.root / name, f"Private {name}.")
        report = self.update("--accept-updates", rc=1)
        self.assertEqual({row["reason"] for row in report["pending_review"]}, {"unknown"})
        report = self.cli("install_skills", "--force", "poteto-tdd", "own", rc=1)
        self.assertEqual(set(report["replaced"]), {"poteto-tdd", "own"})
        self.assertEqual(report["pending_review"], [{"skill": "tdd", "reason": "unknown", "source": "matt"}])
        self.assertIn("Private tdd.", (self.root / "tdd/SKILL.md").read_text(encoding="utf-8"))
        backups = list((self.kit / "build/backup").rglob("SKILL.md"))
        self.assertEqual({p.parent.name for p in backups}, {"poteto-tdd", "own"})
        for path in backups:
            self.assertIn(f"Private {path.parent.name}.", path.read_text(encoding="utf-8"))

    def test_only_clean_upstream_changes_are_accepted(self):
        self.cli("install_skills")
        fixed = self.root / "poteto-tdd/SKILL.md"
        fixed.touch()
        timestamp = fixed.stat().st_mtime_ns
        self.assertFalse(self.cli("install_skills")["installed"])
        self.assertEqual(timestamp, fixed.stat().st_mtime_ns)
        skill(self.ps / "tdd", "Pstack updated.")
        skill(self.root / "tdd", "Private edit.")
        skill(self.root / "own", "Private edit.")
        skill(self.kit / "skills/own", "Own updated.")
        report = self.update(rc=1)
        self.assertEqual({row["skill"]: row["reason"] for row in report["pending_review"]},
                         {"poteto-tdd": "upstream", "tdd": "local", "own": "both"})
        self.assertIn("Pstack.", fixed.read_text(encoding="utf-8"))
        report = self.update("--accept-updates", rc=1)
        self.assertEqual(report["updated"], ["poteto-tdd"])
        self.assertIn("Pstack updated.", fixed.read_text(encoding="utf-8"))
        for name in ("tdd", "own"):
            self.assertIn("Private edit.", (self.root / name / "SKILL.md").read_text(encoding="utf-8"))
        backups = [p.read_text(encoding="utf-8") for p in (self.kit / "build/backup").rglob("SKILL.md")]
        self.assertTrue(any("Pstack." in data for data in backups))
        self.assertFalse(self.update("--accept-updates", rc=1)["updated"])
