import json

from helpers import TempDirCase, needs, run, script, write

LOOP = script("hooks", "seer-loop-stop.sh")
SESSION = script("hooks", "overseer-session-start.sh")

STATE = """---
iteration: 1
max_iterations: 3
completion_promise: "DONE"
session_id:
---

Fix all type errors.
"""


@needs("jq")
class SeerLoopHookTest(TempDirCase):
    def setUp(self):
        super().setUp()
        self.state = write(self.tmp / ".claude/overseer/loop.md", STATE)
        self.transcript = write(self.tmp / "t.jsonl",
                                json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "4 errors left"}]}}) + "\n")

    def fire(self, session="A", **extra):
        payload = {"session_id": session, "cwd": str(self.tmp), "transcript_path": str(self.transcript), **extra}
        return run(["bash", LOOP], stdin=json.dumps(payload), env={"CLAUDE_PROJECT_DIR": str(self.tmp)})

    def test_continues_with_header_and_claims_session(self):
        r = self.fire()
        out = json.loads(r.stdout)
        self.assertEqual(out["decision"], "block")
        self.assertTrue(out["reason"].startswith("[Overseer loop iteration 2/3]"))
        text = self.state.read_text()
        self.assertIn("iteration: 2", text)
        self.assertIn("session_id: A", text)

    def test_other_session_is_ignored(self):
        self.fire("A")
        r = self.fire("B")
        self.assertEqual(r.stdout.strip(), "")

    def test_stops_at_cap(self):
        self.fire(); self.fire()
        r = self.fire()
        self.assertEqual(r.stdout.strip(), "")
        self.assertFalse(self.state.exists())
        self.assertTrue((self.tmp / ".claude/overseer/loop.ended.md").exists())

    def test_promise_ends_loop(self):
        r = self.fire(last_assistant_message="green <promise>DONE</promise>")
        self.assertEqual(r.stdout.strip(), "")
        self.assertIn("promise met", r.stderr)

    def test_promise_from_transcript(self):
        with self.transcript.open("a") as fh:
            fh.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "<promise>DONE</promise>"}]}}) + "\n")
        self.assertIn("promise met", self.fire().stderr)

    def test_corrupt_state_fails_open(self):
        write(self.state, "---\niteration: x\n---\nhi\n")
        r = self.fire()
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.strip(), "")

    def test_cap_over_50_rejected(self):
        write(self.state, STATE.replace("max_iterations: 3", "max_iterations: 99"))
        self.assertIn("between 1 and 50", self.fire().stderr)


class SessionHookTest(TempDirCase):
    def fire(self):
        return run(["bash", SESSION], stdin="{}", env={"CLAUDE_PROJECT_DIR": str(self.tmp)})

    def test_silent_without_state(self):
        self.assertEqual(self.fire().stdout, "")

    def test_active_state_injects_context(self):
        write(self.tmp / "team/OVERSEER.md", "---\nmode: active\nautonomy: guided  # note\nstage: build\nphase: P1\ncard: P1-03\n---\n\n## Now\nBuilding the form.\n\n## Waiting on the owner\n- Keys\n")
        out = self.fire().stdout
        self.assertIn("stage: build, phase: P1, card: P1-03, autonomy: guided", out)
        self.assertIn("Building the form.", out)

    def test_mentions_project_map_when_present(self):
        write(self.tmp / "team/OVERSEER.md", "---\nmode: active\nstage: build\n---\n")
        self.assertNotIn("Project map", self.fire().stdout)
        write(self.tmp / "team/PROJECT-MAP.md", "# Project map\n")
        self.assertIn("Project map: team/PROJECT-MAP.md", self.fire().stdout)

    def test_reports_open_and_blocked_runs(self):
        write(self.tmp / "team/OVERSEER.md", "---\nmode: active\n---\n")
        write(self.tmp / "team/runs/card-p1-01.json", json.dumps({"steps": {"a": {"status": "passed"}, "b": {"status": "pending"}}}, indent=2))
        write(self.tmp / "team/runs/card-p1-02.json", json.dumps({"steps": {"a": {"status": "blocked"}}}, indent=2))
        write(self.tmp / "team/runs/card-p1-00.json", json.dumps({"steps": {"a": {"status": "passed"}}}, indent=2))
        out = self.fire().stdout
        self.assertIn("Open workflow runs: card-p1-01", out)
        self.assertIn("Blocked runs needing the owner: card-p1-02", out)
        self.assertNotIn("card-p1-00", out)

    def test_paused_is_silent(self):
        write(self.tmp / "team/OVERSEER.md", "---\nmode: paused\n---\n")
        self.assertEqual(self.fire().stdout, "")
