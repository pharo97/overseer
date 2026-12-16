import json

from helpers import PY, TempDirCase, run, script, write

UI = script("skills", "ui-floor", "scripts", "ui_check.py")


class UiCheckTest(TempDirCase):
    def check(self, *extra):
        out = self.tmp / "out.json"
        r = run([PY, "-I", UI, "scan", str(self.tmp / "src"), "--json", str(out), *extra])
        data = json.loads(out.read_text()) if out.exists() else {"floor": [], "reflex": []}
        rules = {x["rule"] for x in data["floor"] + data["reflex"]}
        return r, data, rules

    def test_clean_component_passes(self):
        write(self.tmp / "src/styles/globals.css",
              ":root { --color-ink: #111; --background: #fafafa; }\n"
              ".btn { transition: transform 150ms ease, opacity 150ms ease; color: var(--color-ink); }\n"
              ".btn:focus-visible { outline: 2px solid var(--color-ink); }\n"
              "@media (prefers-reduced-motion: reduce) { .btn { transition: none; } }\n")
        write(self.tmp / "src/Hero.tsx",
              'export const Hero = () => <img src="/a.png" alt="Product screen" width={800} height={600} />;\n')
        r, data, rules = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(data["floor"], [])

    def test_floor_findings_fail(self):
        write(self.tmp / "src/app.css",
              ".card { transition: all 0.3s; }\n.panel { transition: height 200ms; width: 100vw; }\n"
              "button { outline: none; }\n@keyframes pop { from { opacity: 0 } }\n")
        write(self.tmp / "src/Card.tsx",
              'export const Card = () => <div style={{ color: "#fff" }} className="bg-[#7c3aed]"><img src="x.png" /></div>;\n')
        r, data, rules = self.check()
        self.assertEqual(r.returncode, 1)
        for rule in ("transition-all", "layout-animation", "viewport-width", "focus-removed",
                     "no-reduced-motion", "literal-color", "img-no-alt"):
            self.assertIn(rule, rules)

    def test_reflex_reports_without_failing_unless_strict(self):
        write(self.tmp / "src/Landing.tsx",
              'export const L = () => <h1 className="bg-clip-text bg-gradient-to-r from-violet-500 to-blue-500 '
              'border-l-4 backdrop-blur-md">\u26a1 Fast</h1>;\n')
        r, _, rules = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)
        for rule in ("gradient-text", "purple-gradient", "side-stripe", "glass-default", "emoji-icon"):
            self.assertIn(rule, rules)
        r, _, _ = self.check("--strict")
        self.assertEqual(r.returncode, 1)

    def test_waiver_needs_reason(self):
        write(self.tmp / "src/a.css",
              "@media (prefers-reduced-motion: reduce) { * { transition: none } }\n"
              "/* ui-floor-ignore transition-all: two-item list, opacity only in practice */\n"
              ".a { transition: all 0.1s; }\n"
              ".b { transition: all 0.1s; } /* ui-floor-ignore transition-all */\n")
        r, data, rules = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertEqual([x["line"] for x in data["floor"]], [4])
        self.assertEqual(data["floor"][0]["rule"], "waiver-without-reason")

    def test_skips_vendor_folders_and_token_files(self):
        write(self.tmp / "src/node_modules/lib/x.css", ".x { transition: all 1s; }\n")
        write(self.tmp / "src/tailwind.config.ts", 'export default { theme: { colors: { ink: "#111" } } };\n')
        r, data, _ = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_bad_usage(self):
        self.assertEqual(run([PY, "-I", UI, "scan", str(self.tmp / "missing")]).returncode, 2)
        self.assertEqual(run([PY, "-I", UI, "scan"]).returncode, 2)
        r = run([PY, "-I", UI, "scan", "--list-rules"])
        self.assertEqual(r.returncode, 0)
        self.assertIn("no-reduced-motion", r.stdout)
