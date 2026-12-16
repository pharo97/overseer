import importlib.util
import json

from helpers import PY, TempDirCase, run, script, write

EVAL = script("skills", "agent-eval", "scripts", "evalkit.py")
spec = importlib.util.spec_from_file_location("evalkit", EVAL)
evalkit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evalkit)


class MathTest(TempDirCase):
    def test_pass_at_k(self):
        self.assertEqual(evalkit.pass_at_k(3, 3, 3), 1.0)
        self.assertEqual(evalkit.pass_at_k(3, 0, 3), 0.0)
        self.assertAlmostEqual(evalkit.pass_at_k(5, 1, 3), 0.6)
        self.assertAlmostEqual(evalkit.pass_hat_k(5, 4, 3), 0.4)
        self.assertEqual(evalkit.pass_hat_k(3, 3, 3), 1.0)

    def stats(self, kind, n, c, h="x"):
        return {"kind": kind, "n": n, "c": c, "case_hashes": {h}}

    def test_verdicts(self):
        v = evalkit.verdict
        self.assertEqual(v({"a": self.stats("capability", 3, 1)}, {"a": self.stats("capability", 3, 3)}, 3)[0], "IMPROVED")
        self.assertEqual(v({"a": self.stats("capability", 3, 3)}, {"a": self.stats("capability", 3, 1)}, 3)[0], "REGRESSED")
        self.assertEqual(v({"a": self.stats("regression", 3, 3)}, {"a": self.stats("regression", 3, 2)}, 3)[0], "REGRESSED")
        self.assertEqual(v({"a": self.stats("capability", 3, 2)}, {"a": self.stats("capability", 3, 2)}, 3)[0], "UNCHANGED")
        self.assertEqual(v({"a": self.stats("capability", 1, 0)}, {"a": self.stats("capability", 1, 1)}, 3)[0], "INCONCLUSIVE")
        self.assertEqual(v({"a": self.stats("capability", 3, 0, "old")}, {"a": self.stats("capability", 3, 3, "new")}, 3)[0], "INCONCLUSIVE")
        self.assertEqual(v({"a": self.stats("capability", 3, 0)}, {"b": self.stats("capability", 3, 3)}, 3)[0], "INCONCLUSIVE")


class CliTest(TempDirCase):
    def ek(self, *args):
        return run([PY, "-I", EVAL, *args], cwd=self.tmp)

    def test_full_upgrade_cycle(self):
        agent = write(self.tmp / ".claude/agents/fixer.md", "v1\n")
        r = self.ek("new", "fixer", "makes-done-file", "--check", "test -f done.txt", "--kind", "capability")
        self.assertEqual(r.returncode, 0, r.stderr)
        for _ in range(3):
            self.assertEqual(self.ek("check", "fixer", "makes-done-file").returncode, 1)
        agent.write_text("v2, better instructions\n")
        write(self.tmp / "done.txt", "ok")
        for _ in range(3):
            self.assertEqual(self.ek("check", "fixer", "makes-done-file").returncode, 0)
        r = self.ek("compare", "fixer")
        self.assertIn("IMPROVED", r.stdout)
        self.assertEqual(r.returncode, 0)
        self.assertIn("pass@3=1.00", self.ek("report", "fixer").stdout)
        rows = [json.loads(l) for l in (self.tmp / "team/evals/history.jsonl").read_text().splitlines()]
        self.assertEqual(len({r["agent_hash"] for r in rows}), 2)

    def test_changed_check_is_inconclusive(self):
        agent = write(self.tmp / ".claude/agents/fixer.md", "v1\n")
        self.ek("new", "fixer", "c", "--check", "false")
        for _ in range(3):
            self.ek("check", "fixer", "c")
        agent.write_text("v2\n")
        self.ek("new", "fixer", "c", "--check", "true", "--force")
        for _ in range(3):
            self.ek("check", "fixer", "c")
        r = self.ek("compare", "fixer")
        self.assertIn("INCONCLUSIVE", r.stdout)
        self.assertEqual(r.returncode, 3)

    def test_self_grading_refused(self):
        write(self.tmp / ".claude/agents/fixer.md", "v1\n")
        self.ek("new", "fixer", "c", "--check", "true")
        self.assertNotEqual(self.ek("record", "fixer", "c", "pass", "--grader", "fixer").returncode, 0)
        self.assertEqual(self.ek("record", "fixer", "c", "pass", "--grader", "judge").returncode, 0)

    def test_output_is_redacted_and_names_validated(self):
        write(self.tmp / ".claude/agents/fixer.md", "v1\n")
        self.ek("new", "fixer", "c", "--check", "echo token=abc123secret; exit 1")
        self.ek("check", "fixer", "c")
        self.assertNotIn("abc123secret", (self.tmp / "team/evals/history.jsonl").read_text())
        self.assertNotEqual(self.ek("new", "../etc", "x", "--check", "true").returncode, 0)
