import json
import subprocess
from pathlib import Path

from helpers import PY, TempDirCase, needs, run, script, write

READ = script("skills", "revamp", "scripts", "design_read.py")
UI = script("skills", "ui-floor", "scripts", "ui_check.py")
FLOW = script("skills", "workflow", "scripts", "flow.py")
CSS = """:root { --brand: #0f766e; --ink: rgb(17, 24, 39); --muted: 215 16% 47%; }
#fade { opacity: 1; }
#add, #dad:hover { color: var(--ink); }
body { font-family: "Inter", sans-serif; font-size: 16px; color: #111827; }
.btn { background: #0f766e; border-radius: 8px; box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1); transition: opacity 150ms; }
"""


class DesignReadTest(TempDirCase):
    def site(self, css=CSS, pages=("index.html", "pricing.html")):
        write(self.tmp / "site/style.css", css)
        for old in (self.tmp / "site").glob("*.html"):
            old.unlink()
        for p in pages:
            write(self.tmp / "site" / p, '<a href="#abc">Top</a><h1 class="text-violet-500">Hi</h1>\n')

    def read(self, name):
        out = self.tmp / name
        r = run([PY, "-I", READ, "read", str(self.tmp / "site"), "--json", str(out)])
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(out.read_text())

    def compare(self, choice, *extra):
        return run([PY, "-I", READ, "compare", str(self.tmp / "b.json"), str(self.tmp / "a.json"), "--choice", choice, *extra])

    def test_reads_the_real_system(self):
        self.site()
        d = self.read("b.json")
        self.assertEqual(d["colors"]["#0f766e"], 2)
        self.assertEqual(d["colors"]["#111827"], 2)     # rgb() and hex are the same colour
        self.assertIn("#65758b", d["colors"])           # bare HSL token
        self.assertIn("tailwind violet-500", d["colors"])
        for not_a_colour in ("#ffaadd", "#aadddd", "#aabbcc", "#ddaadd"):
            self.assertNotIn(not_a_colour, d["colors"])
        self.assertEqual(d["fonts"], {"Inter": 1})
        self.assertEqual(d["pages"], ["/", "/pricing.html"])
        self.assertEqual(d["tokens"]["--brand"], "#0f766e")

    def test_oklch_is_the_same_colour_as_its_hex(self):
        self.site("a { color: oklch(0.6279 0.2577 29.23); }\n")
        self.assertIn("#ff0000", self.read("b.json")["colors"])

    def test_keep_holds_when_only_layout_changes(self):
        self.site()
        self.read("b.json")
        self.site(CSS.replace("#0f766e", "#0F766E") + ".grid { display: grid; gap: 24px; }\n")
        self.read("a.json")
        r = self.compare("keep")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_keep_and_upgrade_fail_on_a_new_colour_or_font(self):
        self.site()
        self.read("b.json")
        self.site(CSS + '.x { color: #e11d48; font-family: "Poppins"; }\n')
        self.read("a.json")
        for choice in ("keep", "upgrade"):
            r = self.compare(choice)
            self.assertEqual(r.returncode, 1)
            self.assertIn("#e11d48", r.stdout)
            self.assertIn("Poppins", r.stdout)
        self.assertEqual(self.compare("keep", "--allow", "#E11D48", "--allow", "poppins").returncode, 0)

    def test_new_fails_when_the_old_brand_lingers(self):
        self.site()
        self.read("b.json")
        self.site(CSS.replace("Inter", "Fraunces"))
        self.read("a.json")
        r = self.compare("new")
        self.assertEqual(r.returncode, 1)
        self.assertIn("old colour still in use: #0f766e", r.stdout)
        self.assertNotIn("Fraunces", r.stdout)

    def test_lost_page_fails_unless_moved(self):
        self.site()
        self.read("b.json")
        self.site(pages=("index.html", "plans.html"))
        self.read("a.json")
        self.assertIn("page disappeared: /pricing.html", self.compare("keep").stdout)
        self.assertEqual(self.compare("keep", "--moved", "/pricing.html=/plans.html").returncode, 0)
        self.assertEqual(self.compare("keep", "--moved", "/pricing.html=/nowhere.html").returncode, 1)

    def test_approvals_need_a_reason(self):
        self.site()
        self.read("b.json")
        self.site(CSS + ".x { color: #e11d48; }\n")
        self.read("a.json")
        ok = write(self.tmp / "ok.txt", "# approved\nallow #e11d48: owner wants a sale colour\naccept landmark: footer list is text now\n")
        self.assertEqual(self.compare("keep", "--approved", str(ok)).returncode, 0)
        bad = write(self.tmp / "bad.txt", "allow #e11d48\n")
        self.assertEqual(self.compare("keep", "--approved", str(bad)).returncode, 2)

    def test_empty_or_mixed_records_prove_nothing(self):
        self.site("p { margin: 0; }\n", pages=())
        self.read("b.json")
        self.read("a.json")
        self.assertEqual(self.compare("keep").returncode, 2)
        self.site()
        d = self.read("b.json")
        write(self.tmp / "a.json", json.dumps({**d, "source": "rendered"}))
        self.assertIn("like with like", self.compare("keep").stderr)


@needs("git")
class RemovedTest(TempDirCase):
    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        write(self.tmp / "Nav.tsx", '<nav><button aria-label="Close" className="focus-visible:ring">x</button></nav>\n<img src="a.png" alt="Shop" />\n')
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "before")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.tmp, check=True, capture_output=True)

    def removed(self, *args):
        return run([PY, "-I", UI, "removed", *args], cwd=self.tmp)

    def test_lost_access_is_reported(self):
        write(self.tmp / "Nav.tsx", '<nav><button className="rounded">x</button></nav>\n<img src="a.png" />\n')
        r = self.removed()
        self.assertEqual(r.returncode, 1)
        for key in ("accessible-name", "focus-style", "alt-text"):
            self.assertIn(f"- {key}:", r.stdout)
        self.assertNotIn("- landmark:", r.stdout)

    def test_equivalent_or_moved_is_not_a_loss(self):
        write(self.tmp / "Nav.tsx", "<div />\n")
        write(self.tmp / "Header.tsx", '<nav><button aria-labelledby="c" className="focus:ring">x</button></nav>\n<img src="b.png" alt="Shop" />\n')
        r = self.removed()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_accept_needs_a_known_signal_and_reason(self):
        write(self.tmp / "Nav.tsx", '<nav><button aria-label="Close" className="focus-visible:ring">x</button></nav>\n')
        self.assertEqual(self.removed("--accept", "alt-text").returncode, 2)
        self.assertEqual(self.removed("--accept", "alt-text: the photo is gone").returncode, 0)
        write(self.tmp / "ok.txt", "allow #fff: x\naccept alt-text: the photo is gone\n")
        self.assertEqual(self.removed("--approved", "ok.txt").returncode, 0)

    def test_bad_ref_is_an_error_not_a_pass(self):
        self.assertEqual(self.removed("--base", "no-such-ref").returncode, 2)


@needs("git")
class RevampWorkflowTest(TempDirCase):
    def flow(self, *args, code=0):
        r = run([PY, "-I", FLOW, *args], cwd=self.tmp)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r

    def test_proof_fails_when_the_choice_is_broken(self):
        git = lambda *a: subprocess.run(["git", *a], cwd=self.tmp, check=True, capture_output=True)
        git("init", "-q")
        write(self.tmp / "site/index.html", '<html lang="en"><main><img src="a.png" alt="Shop"></main></html>\n')
        write(self.tmp / "site/style.css", "body { font-family: Inter; }\n:root { --brand: #0f766e; }\n")
        git("add", ".")
        git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "before")
        read = lambda name: run([PY, "-I", READ, "read", "site", "--json", f"team/revamp/{name}.json"], cwd=self.tmp)
        read("before")
        for name in ("BEFORE.md", "LOOK.md", "FLOW.md", "PLAN.md", "PROOF.md"):
            write(self.tmp / "team/revamp" / name, "notes\n")
        write(self.tmp / "DESIGN.md", "# Design\n")
        for src in (READ, UI):
            write(self.tmp / "team/tools" / src.rsplit("/", 1)[1], Path(src).read_text(encoding="utf-8"))
        self.flow("start", "revamp", "--var", "choice=keep", "--var", "site=site", "--var", "base=HEAD", "--id", "r")
        for step in ("record", "review-look", "review-flow", "direction"):
            self.flow("begin", "r", step)
            self.flow("done", "r", step)
        self.flow("begin", "r", "first-page", code=2)   # the owner has not approved the direction
        self.flow("begin", "r", "approve-direction")
        self.flow("done", "r", "approve-direction")
        self.flow("approve", "r", "approve-direction", "--by", "Sam")
        self.flow("begin", "r", "first-page")
        self.flow("done", "r", "first-page")
        self.flow("begin", "r", "approve-first-page")
        self.flow("done", "r", "approve-first-page")
        self.flow("approve", "r", "approve-first-page", "--by", "Sam")
        self.flow("begin", "r", "rest")
        self.flow("done", "r", "rest")
        write(self.tmp / "site/style.css", "body { font-family: Inter; }\n:root { --brand: #e11d48; }\n")
        read("after")
        self.flow("begin", "r", "prove")
        r = run([PY, "-I", FLOW, "done", "r", "prove"], cwd=self.tmp)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("#e11d48", r.stdout + r.stderr + (self.tmp / "team/runs/r.json").read_text())
