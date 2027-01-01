"""Exercise the publisher against a disposable local Git remote."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

KIT = Path(__file__).resolve().parents[1]
RECORD = "tools/upstream_versions.json"


class SyncTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = base = Path(tmp.name)
        self.kit = kit = base / "kit"
        self.remote = base / "remote.git"
        self.env = dict(os.environ, HOME=str(base), USERPROFILE=str(base),
                        DSH_SKILLS_UPSTREAM_ROOT=str(base), DSH_SKILLS_DIR=str(base / "installed"),
                        GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_EMAIL="test@example.org", GIT_COMMITTER_EMAIL="test@example.org",
                        GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test", PYTHONUTF8="1")
        self.expected = {}
        for key, repo in [("pstack", base / "plugins"), ("matt", base / "skills")]:
            self.git(base, "init", "-b", "main", str(repo))
            self.git(repo, "commit", "--allow-empty", "-m", "source")
            self.expected[key] = self.git(repo, "rev-parse", "HEAD")
            self.git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        self.git(base, "init", "--bare", "-b", "main", str(self.remote))
        self.git(base, "init", "-b", "main", str(kit))
        self.git(kit, "remote", "add", "origin", str(self.remote))
        (kit / "tools").mkdir()
        for f in ["kit_paths.py", "kit_config.json", "sync_repo.py"]:
            shutil.copyfile(KIT / "tools" / f, kit / "tools" / f)
        (kit / "tools/verify_kit.py").write_text("raise SystemExit(0)\n")
        (kit / RECORD).write_text("{}\n")
        (kit / ".gitignore").write_text("build/\n")
        (kit / "build").mkdir()
        self.report = kit / "build/update-report.json"
        self.report.write_text(json.dumps(dict(needs_review=False, when="2027-01-01")))
        self.git(kit, "add", ".")
        self.git(kit, "commit", "-m", "base")
        self.git(kit, "push", "-u", "origin", "main")
        self.start = self.git(kit, "rev-parse", "HEAD")

    def git(self, root, *args):
        return subprocess.check_output(["git", *args], cwd=root, env=self.env, stderr=subprocess.PIPE,
                                       encoding="utf-8").strip()

    def sync(self, *args, success=True):
        r = subprocess.run([sys.executable, "-B", "tools/sync_repo.py", *args], cwd=self.kit,
                           env=self.env, capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode == 0, success, r.stdout + r.stderr)
        return r.stdout

    def test_verify_then_publish_only_versions_and_repeat(self):
        self.sync("--check")
        self.assertEqual(self.git(self.kit, "status", "--porcelain"), "")
        self.assertEqual(self.git(self.remote, "rev-parse", "main"), self.start)
        self.sync()
        self.assertEqual(self.git(self.remote, "diff", "--name-only", self.start, "main"), RECORD)
        self.assertEqual(json.loads(self.git(self.remote, "show", "main:" + RECORD)), self.expected)
        self.sync()
        self.assertEqual(self.git(self.remote, "rev-list", "--count", "main"), "2")

    def test_no_personal_changes_in_push(self):
        (self.kit / "private.txt").write_text("unpublished")
        self.git(self.kit, "add", "private.txt")
        self.sync(success=False)
        self.assertEqual(self.git(self.kit, "diff", "--cached", "--name-only"), "private.txt")
        self.git(self.kit, "commit", "-m", "personal changes")
        self.sync(success=False)
        self.assertEqual(self.git(self.remote, "rev-parse", "main"), self.start)

    def test_missing_report_review_or_failed_verification_prevents_commit(self):
        self.report.unlink()
        self.sync(success=False)
        self.report.write_text('{"needs_review": true}')
        self.sync(success=False)
        self.report.write_text('{"needs_review": false}')
        (self.kit / "tools/verify_kit.py").write_text("raise SystemExit(1)\n")
        self.sync(success=False)
        self.assertEqual(self.git(self.kit, "rev-parse", "HEAD"), self.start)

    def test_retry_after_rejected_push(self):
        self.git(self.remote, "config", "receive.denyNonFastForwards", "true")
        self.git(self.remote, "config", "receive.hideRefs", "refs/heads/main")
        self.sync(success=False)
        self.assertNotEqual(self.git(self.kit, "rev-parse", "HEAD"), self.start)
        self.git(self.remote, "config", "--unset", "receive.hideRefs")
        self.sync()
        self.assertEqual(self.git(self.remote, "rev-list", "--count", "main"), "2")

    def test_missing_remote_branch_is_not_recreated_with_unrelated_history(self):
        self.git(self.remote, "update-ref", "-d", "refs/heads/main")
        self.sync(success=False)
        self.assertEqual(self.git(self.remote, "branch", "--list", "main"), "")

    def test_never_publish_local_tags(self):
        self.git(self.kit, "config", "push.followTags", "true")
        self.git(self.kit, "tag", "-a", "private", "-m", "private annotation")
        self.sync()
        self.assertEqual(self.git(self.remote, "tag"), "")

    def test_reject_additional_push_destination(self):
        other = self.base / "other.git"
        self.git(self.base, "clone", "--bare", str(self.remote), str(other))
        for dest in (self.remote, other):
            self.git(self.kit, "remote", "set-url", "--add", "--push", "origin", str(dest))
        self.sync(success=False)
        for dest in (self.remote, other):
            self.assertEqual(self.git(dest, "rev-parse", "main"), self.start)
