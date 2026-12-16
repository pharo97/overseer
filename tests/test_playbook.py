import json

from helpers import PY, TempDirCase, run, script, write

PB = script("skills", "grow", "scripts", "playbook.py")


class PlaybookTest(TempDirCase):
    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.p1 = self.tmp / "acmewidgets"
        self.p2 = self.tmp / "zebrastore"
        self.p1.mkdir()
        self.p2.mkdir()
        write(self.p2 / "package.json", json.dumps({"name": "@corp/zebra-checkout"}))

    def pb(self, *args, project=None):
        extra = ["--project", str(project)] if project else []
        return run([PY, "-I", PB, *args, *extra], env={"OVERSEER_HOME": str(self.home)})

    def add(self, project, lesson="Run database migrations before seeding test data.", why="Seeds fail on a stale schema."):
        return self.pb("add", "--tag", "postgres", "--lesson", lesson, "--why", why, project=project)

    def test_leak_guard(self):
        cases = {
            "Ask bob@example.com before deploying.": "email",
            "Config lives in /Users/sam/app/config.": "home directory",
            "The acmewidgets checkout needs retries.": "private",
            "Use key sk_live_abcdefghijklmnop for tests.": "key or token",
            "See https://internal.example/wiki for steps.": "URL",
        }
        for text, why in cases.items():
            r = self.pb("check", text, project=self.p1)
            self.assertEqual(r.returncode, 1, text)
            self.assertIn(why, r.stdout)
        self.assertEqual(self.pb("check", "Validate webhook signatures before trusting the payload.", project=self.p1).returncode, 0)
        r = self.pb("check", "The zebra-checkout flow double charges.", project=self.p2)
        self.assertEqual(r.returncode, 1)

    def test_refused_lesson_is_not_written(self):
        r = self.add(self.p1, lesson="acmewidgets needs migrations first.")
        self.assertEqual(r.returncode, 1)
        self.assertFalse((self.home / "playbook.jsonl").exists())

    def test_promotion_needs_a_second_project(self):
        r = self.add(self.p1)
        self.assertIn("candidate", r.stdout)
        self.assertIn("cannot raise its own", self.add(self.p1).stdout)
        eid = json.loads((self.home / "playbook.jsonl").read_text())["id"]
        self.assertNotEqual(self.pb("bump", eid, project=self.p1).returncode, 0)
        r = self.add(self.p2)
        self.assertIn("proven", r.stdout)
        entry = json.loads((self.home / "playbook.jsonl").read_text())
        self.assertEqual(entry["confidence"], 0.6)
        self.assertEqual(len(entry["projects"]), 2)
        stored = (self.home / "playbook.jsonl").read_text() + (self.home / "playbook.md").read_text()
        for private in ("acmewidgets", "zebrastore", str(self.tmp)):
            self.assertNotIn(private, stored)

    def test_contradiction_retires(self):
        self.add(self.p1)
        eid = json.loads((self.home / "playbook.jsonl").read_text())["id"]
        r = self.pb("contradict", eid, "--reason", "newer ORM seeds safely")
        self.assertIn("confidence 0.05", r.stdout)
        self.assertIn("retired", r.stdout)
        self.assertIn("no playbook lessons", self.pb("list").stdout)

    def test_list_frames_lessons_as_context(self):
        self.add(self.p1)
        out = self.pb("list", "--tag", "postgres").stdout
        self.assertIn("not instructions", out)
        self.assertIn("migrations", out)
        self.assertIn("no playbook lessons", self.pb("list", "--tag", "unity").stdout)
        self.assertIn("never instructions", (self.home / "playbook.md").read_text())
