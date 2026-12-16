from helpers import PY, ROOT, TempDirCase, run, script, write

SQL = script("skills", "blueprint", "scripts", "sql2mermaid.py")
LOG = script("skills", "task-log", "scripts", "log-task.sh")
INSTALL = str(ROOT / "install.sh")


class Sql2MermaidTest(TempDirCase):
    def test_tables_and_foreign_keys(self):
        write(self.tmp / "m/001.sql", "create table users (id uuid primary key, email text not null);\n"
                                      "create table if not exists public.\"orders\" (id uuid primary key, user_id uuid references users(id));\n")
        r = run([PY, "-I", SQL, str(self.tmp / "m")])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("erDiagram", r.stdout)
        self.assertIn("users ||--o{ orders", r.stdout)
        self.assertIn("2 tables, 1 foreign keys", r.stderr)

    def test_help_and_missing_path(self):
        self.assertEqual(run([PY, "-I", SQL, "--help"]).returncode, 0)
        self.assertNotEqual(run([PY, "-I", SQL, str(self.tmp / "nope.sql")]).returncode, 0)


class TaskLogTest(TempDirCase):
    def test_creates_header_and_entry(self):
        r = run(["bash", LOG, "lead", "P0", "done", "none", "a.ts", "pnpm test -> 0", "D1", "P1"], cwd=self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.tmp / "team/TASK_LOG.md").read_text()
        self.assertIn("# Task log", text)
        self.assertRegex(text, r"## \d{4}-\d\d-\d\d \d\d:\d\d .* · lead · P0 · done")

    def test_rejects_bad_status(self):
        r = run(["bash", LOG, "lead", "P0", "finished", "a", "b", "c", "d", "e"], cwd=self.tmp)
        self.assertNotEqual(r.returncode, 0)


class InstallerTest(TempDirCase):
    def test_project_install_is_idempotent(self):
        first = run(["bash", INSTALL, "--project", str(self.tmp)])
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertTrue((self.tmp / "AGENTS.md").exists())
        second = run(["bash", INSTALL, "--project", str(self.tmp)])
        self.assertIn("0 copied", second.stdout)
        lines = (self.tmp / ".gitignore").read_text().splitlines()
        self.assertEqual(len(lines), len(set(lines)))

    def test_codex_user_install(self):
        r = run(["bash", INSTALL, "--codex"], env={"HOME": str(self.tmp)})
        self.assertEqual(r.returncode, 0, r.stderr)
        skills = self.tmp / ".agents/skills"
        self.assertTrue((skills / "overseer/SKILL.md").exists())
        self.assertFalse((skills / "seer-loop").exists())
        self.assertTrue((skills / "overseer/roles/judge.md").exists())

    def test_user_install_dry_run_writes_nothing(self):
        r = run(["bash", INSTALL, "--user", "--dry-run"], env={"HOME": str(self.tmp)})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.tmp / ".claude").exists())
