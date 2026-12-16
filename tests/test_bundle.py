import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import PY, ROOT, run, script


class BundleTest(unittest.TestCase):
    def test_validator_passes(self):
        r = run([PY, "-I", script("scripts", "validate_bundle.py")])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)

    def test_python_scripts_compile(self):
        for f in ROOT.rglob("*.py"):
            if ".git" in f.parts:
                continue
            r = run([PY, "-I", "-m", "py_compile", str(f)])
            self.assertEqual(r.returncode, 0, f"{f}: {r.stderr}")

    def test_shell_scripts_parse(self):
        for f in list(ROOT.glob("hooks/*.sh")) + list(ROOT.glob("skills/*/scripts/*.sh")) + [ROOT / "install.sh"]:
            r = run(["bash", "-n", str(f)])
            self.assertEqual(r.returncode, 0, f"{f}: {r.stderr}")


class ValidatorCatchesLeaksTest(unittest.TestCase):
    def setUp(self):
        self.copy = Path(tempfile.mkdtemp(prefix="overseer-bundle-")) / "b"
        shutil.copytree(ROOT, self.copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))

    def tearDown(self):
        shutil.rmtree(self.copy.parent, ignore_errors=True)

    def validate(self):
        return run([PY, "-I", script("scripts", "validate_bundle.py"), str(self.copy)])

    def test_personal_path_fails(self):
        (self.copy / "skills/lean/notes.md").write_text("see /Users/somebody/projects/x\n")
        r = self.validate()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("personal path", r.stdout)

    def test_hidden_unicode_fails(self):
        (self.copy / "skills/lean/notes.md").write_text("harmless\u200b text\n")
        self.assertIn("hidden Unicode", self.validate().stdout)

    def test_bad_skill_name_fails(self):
        f = self.copy / "skills/lean/SKILL.md"
        f.write_text(f.read_text().replace("name: lean", "name: Lean_Mode", 1))
        self.assertIn("Agent Skills spec", self.validate().stdout)


if __name__ == "__main__":
    unittest.main()
