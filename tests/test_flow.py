import importlib.util
import json

from helpers import PY, TempDirCase, run, script, write

FLOW = script("skills", "workflow", "scripts", "flow.py")
spec = importlib.util.spec_from_file_location("flow", FLOW)
flow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flow)


class ConditionTest(TempDirCase):
    def test_conditions(self):
        env = {"sensitive": "yes", "autonomy": "autopilot", "off": "false"}
        self.assertTrue(flow.condition("sensitive", env))
        self.assertFalse(flow.condition("off", env))
        self.assertTrue(flow.condition("not off", env))
        self.assertFalse(flow.condition("autonomy != autopilot", env))
        self.assertTrue(flow.condition("off or autonomy == autopilot", env))
        self.assertFalse(flow.condition("sensitive and off", env))
        with self.assertRaises(ValueError):
            flow.condition("__import__('os')", env)

    def test_render_quotes_values_in_commands(self):
        env = {"card": "P1; rm -rf ~", "acceptance": "pnpm test -t 'x'"}
        self.assertEqual(flow.render("test -f {{card}}", env, quote=True), "test -f 'P1; rm -rf ~'")
        self.assertEqual(flow.render("{{acceptance}}", env, quote=True, raw={"acceptance"}), "pnpm test -t 'x'")

    def test_workflow_checks(self):
        bad = {"steps": [{"id": "a", "depends_on": ["b"]}, {"id": "b", "depends_on": ["a"]}]}
        self.assertIn("cycle", " ".join(flow.check_workflow(bad)))
        self.assertTrue(flow.check_workflow({"steps": [{"id": "a", "on_fail": "b"}, {"id": "b", "depends_on": ["a"]}]}))
        self.assertTrue(flow.check_workflow({"steps": [{"id": "a", "depends_on": ["zzz"]}]}))
        self.assertTrue(flow.check_workflow({"steps": [{"id": "a", "when": "x(1)"}]}))
        self.assertEqual(flow.check_workflow({"steps": [{"id": "a"}, {"id": "b", "depends_on": ["a"], "on_fail": "a"}]}), [])


class CardRunTest(TempDirCase):
    def f(self, *args):
        return run([PY, "-I", FLOW, *args], cwd=self.tmp)

    def start(self, **extra):
        args = ["start", "card", "--var", "card=P1-01", "--var", "owner=backend", "--var", "acceptance=test -f ok.txt"]
        for k, v in extra.items():
            args += ["--var", f"{k}={v}"]
        r = self.f(*args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return "card-p1-01"

    def state(self, rid):
        return json.loads((self.tmp / f"team/runs/{rid}.json").read_text())

    def step(self, rid, sid, ok=True, reason="bad"):
        self.assertEqual(self.f("begin", rid, sid).returncode, 0)
        return self.f("done", rid, sid) if ok else self.f("fail", rid, sid, "--reason", reason)

    def test_happy_path_autopilot(self):
        rid = self.start(autonomy="autopilot")
        write(self.tmp / "team/directives/P1-01.md", "d")
        self.assertEqual(self.step(rid, "directive").returncode, 0)
        r = self.step(rid, "build")
        self.assertEqual(r.returncode, 1)  # verify fails: ok.txt missing, so the builder cannot claim done
        self.assertEqual(self.state(rid)["steps"]["build"]["status"], "running")
        write(self.tmp / "ok.txt", "")
        self.assertEqual(self.f("done", rid, "build").returncode, 0)
        self.assertEqual(self.step(rid, "cleanup").returncode, 0)
        write(self.tmp / "team/reports/P1-01-judge.md", "PASS")
        r = self.step(rid, "judge")
        self.assertIn("ready", r.stdout)
        st = self.state(rid)["steps"]
        self.assertEqual(st["security"]["status"], "skipped")
        self.assertEqual(st["owner-review"]["status"], "skipped")
        self.assertEqual(self.step(rid, "log").returncode, 0)
        self.assertIn("complete", self.f("status").stdout + self.f("next", rid).stdout)

    def test_judge_failure_loops_back_then_blocks(self):
        rid = self.start(autonomy="autopilot")
        write(self.tmp / "team/directives/P1-01.md", "d")
        write(self.tmp / "ok.txt", "")
        write(self.tmp / "team/reports/P1-01-judge.md", "FAIL")
        self.step(rid, "directive")
        for attempt in range(3):
            self.step(rid, "build")
            self.step(rid, "cleanup")
            r = self.step(rid, "judge", ok=False, reason=f"missing validation {attempt}")
            if attempt < 2:
                self.assertIn("looping back to build", r.stdout)
                self.assertEqual(self.state(rid)["steps"]["judge"]["status"], "pending")
        self.assertIn("BLOCKED", r.stdout)
        self.assertEqual(r.returncode, 1)
        self.assertIn("blocked", self.f("status", rid).stdout)

    def test_owner_gate_and_resume_from_disk(self):
        rid = self.start(autonomy="guided", sensitive="no")
        write(self.tmp / "team/directives/P1-01.md", "d")
        write(self.tmp / "ok.txt", "")
        write(self.tmp / "team/reports/P1-01-judge.md", "PASS")
        for sid in ("directive", "build", "cleanup", "judge"):
            self.step(rid, sid)
        r = self.step(rid, "owner-review")
        self.assertIn("waiting on the owner", r.stdout)
        self.assertNotEqual(self.f("begin", rid, "log").returncode, 0)
        self.assertNotEqual(self.f("approve", rid, "owner-review", "--by", "claude").returncode, 0)
        self.assertEqual(self.f("approve", rid, "owner-review", "--by", "sam").returncode, 0)
        nxt = json.loads(self.f("next", rid, "--json").stdout)
        self.assertEqual([s["step"] for s in nxt["ready"]], ["log"])

    def test_parallel_ready_and_graph_and_stats(self):
        r = self.f("start", "recon", "--var", "has_code=yes", "--var", "has_setup=no")
        rid = r.stdout.split()[1]
        nxt = json.loads(self.f("next", rid, "--json").stdout)
        self.assertEqual({s["step"] for s in nxt["ready"]}, {"scan", "map"})
        write(self.tmp / ".overseer/scan.json", "{}")
        self.step(rid, "scan")
        nxt = json.loads(self.f("next", rid, "--json").stdout)
        self.assertEqual({s["step"] for s in nxt["ready"]}, {"map", "scout", "research"})
        g = self.f("graph", rid).stdout
        self.assertIn("flowchart TD", g)
        self.assertIn("class scan passed", g)
        self.assertIn("lead", self.f("stats").stdout)

    def test_missing_inputs_and_bad_ids(self):
        self.assertNotEqual(self.f("start", "card").returncode, 0)
        self.assertNotEqual(self.f("status", "../../etc").returncode, 0)
        self.assertNotEqual(self.f("start", "../x").returncode, 0)
