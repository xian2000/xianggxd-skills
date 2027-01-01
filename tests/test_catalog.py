"""Black-box checks for the local catalog and its installed search command."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KIT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = base = Path(tmp.name)
        self.root = base / ".agents/skills"
        self.ws = self.root / "which-skill"
        self.kit = base / "kit"
        shutil.copytree(KIT / "tools", self.kit / "tools", ignore=shutil.ignore_patterns(
            "__pycache__", "kit_config.local.json", "skill_catalog.json"))
        shutil.copytree(KIT / "skills/which-skill", self.kit / "skills/which-skill")
        shutil.copytree(KIT / "skills/which-skill", self.ws)
        (self.kit / "SKILLS-CN.md").write_text("| \x60poteto-tdd\x60 | 回归测试 |\n", encoding="utf-8")
        for path in ("plugins/pstack/skills/tdd", "skills/skills/engineering/tdd",
                     ".agents/skills/tdd", ".agents/skills/poteto-tdd", ".agents/skills/extra"):
            folder = base / path
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(
                f"---\nname: {folder.name}\ndescription: >-\n  {folder.name} test\n"
                "disable-model-invocation: true\n---\nA local skill.\n", encoding="utf-8")

    def cli(self, *args, rc=0):
        env = dict(os.environ, USERPROFILE=str(self.base), HOME=str(self.base),
                   DSH_SKILLS_DIR=str(self.root), DSH_SKILLS_UPSTREAM_ROOT=str(self.base),
                   PYTHONUTF8="1")
        p = subprocess.run([sys.executable, "-B", *args], cwd=self.kit, env=env,
                           capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode, rc, p.stdout + p.stderr)
        return p.stdout

    def test_only_local_bundle_changes(self):
        self.cli("tools/build_catalog.py")
        self.assertFalse((self.kit / "tools/skill_catalog.json").exists())
        catalog = self.ws / "skill_catalog.json"
        rows = json.loads(catalog.read_text(encoding="utf-8"))
        self.assertEqual({r["n"]: r["o"] for r in rows},
                         {"tdd":"matt", "poteto-tdd":"pstack", "which-skill":"mine", "extra":"other"})
        self.assertIn(("manual", "extra test"), [(r["v"], r["d"]) for r in rows])
        changed = catalog.stat().st_mtime_ns
        self.cli("tools/build_catalog.py")
        self.assertEqual(changed, catalog.stat().st_mtime_ns)
        self.cli("tools/build_catalog.py", "--check")
        catalog.write_text("invalid", encoding="utf-8")
        self.cli("tools/build_catalog.py", "--check", rc=1)
        self.assertEqual("invalid", catalog.read_text(encoding="utf-8"))

    def test_installed_search(self):
        self.cli("tools/build_catalog.py")
        search = self.ws / "search.py"
        self.assertIn("poteto-tdd", self.cli(search, "回归", "--limit", "1"))
        self.assertIn("matt", self.cli(search, "tdd", "--limit", "1"))
        self.assertIn("other", self.cli(search, "extra"))
        self.assertNotIn("poteto-tdd", self.cli(search, "tdd", "--limit", "1"))
        self.assertNotIn("extra", self.cli(search, "no-such-word"))
        (self.ws / "skill_catalog.json").unlink()
        self.assertIn("extra", self.cli(search, "extra"))

    def test_distinguish_client_defaults_and_report_conflicts(self):
        policy = self.root / "tdd/agents/openai.yaml"
        policy.parent.mkdir()
        policy.write_text("interface:\n  display_name: TDD\npolicy:\n  allow_implicit_invocation: false\n")
        self.cli("tools/build_catalog.py")
        rows = {r["n"]:r for r in json.loads((self.ws / "skill_catalog.json").read_bytes())}
        self.assertEqual((rows["tdd"]["v"], rows["tdd"]["codex"]), ("manual", "manual"))
        self.assertEqual((rows["extra"]["v"], rows["extra"]["codex"]), ("manual", "auto"))
        result = json.loads(self.cli("tools/build_catalog.py", "--client", "codex", "--json"))
        self.assertIn("extra", [r["name"] for r in result["auto"]])
        self.assertIn("tdd", [r["name"] for r in result["manual"]])
        self.assertIn("Codex auto", self.cli(self.ws / "search.py", "extra"))
        policy.write_text("policy:\n  allow_implicit_invocation: true\n")
        self.cli("tools/build_catalog.py", "--check", rc=1)

    def test_search_utf8_when_redirected_under_gbk(self):
        self.cli("tools/build_catalog.py")
        env = dict(os.environ, PYTHONIOENCODING="gbk")

        def search(word):
            return subprocess.run([sys.executable, "-B", self.ws / "search.py", word],
                                  env=env, capture_output=True, check=True)

        with self.subTest("match"):
            self.assertIn("回归测试", search("回归").stdout.decode("utf-8"))
        with self.subTest("no match"):
            self.assertIn("未找到匹配项", search("no-such-word").stdout.decode("utf-8"))
        with self.subTest("fallback"):
            (self.ws / "skill_catalog.json").unlink()
            self.assertIn("目录缺失或无效", search("extra").stderr.decode("utf-8"))
