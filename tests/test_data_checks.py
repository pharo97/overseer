import json

from helpers import PY, TempDirCase, run, script, write

NB = script("skills", "data-checks", "scripts", "nb_check.py")
DC = script("skills", "data-checks", "scripts", "data_check.py")


def notebook(cells):
    out = []
    for kind, src, count, outputs in cells:
        cell = {"cell_type": kind, "source": src, "metadata": {}}
        if kind == "code":
            cell.update(execution_count=count, outputs=outputs or [])
        out.append(cell)
    return json.dumps({"cells": out, "metadata": {}, "nbformat": 4, "nbformat_minor": 5})


class NotebookCheckTest(TempDirCase):
    def run_nb(self, *extra):
        out = self.tmp / "nb.json"
        r = run([PY, "-I", NB, str(self.tmp / "nbs"), "--json", str(out), *extra])
        data = json.loads(out.read_text()) if out.exists() else {"floor": [], "warn": []}
        return r, {f["rule"] for f in data["floor"]}, {f["rule"] for f in data["warn"]}

    def test_clean_notebook_passes(self):
        write(self.tmp / "nbs/clean.ipynb", notebook([
            ("markdown", "# Weekly orders: did the new checkout raise conversion?", None, None),
            ("code", "import duckdb\ndf = duckdb.sql('select 1').df()", 1, []),
            ("code", "df.describe()", 2, [{"output_type": "execute_result", "data": {"text/plain": "count 1"}}]),
        ]))
        r, floor, warn = self.run_nb()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(floor, set())

    def test_floor_findings_and_no_secret_echo(self):
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        write(self.tmp / "nbs/messy.ipynb", notebook([
            ("code", f"aws_key = '{key}'", 3, []),
            ("code", "conn = 'postgresql://analyst:hunter2pw@db.internal/prod'", 1, []),
            ("code", "df = load('/Users/" + "sam/Desktop/orders.csv')", None, []),
            ("code", "1/0", 2, [{"output_type": "error", "ename": "ZeroDivisionError", "evalue": "x", "traceback": []}]),
            ("code", "!pip install pandas", 4, []),
        ]))
        r, floor, warn = self.run_nb()
        self.assertEqual(r.returncode, 1)
        for rule in ("secret", "connection-credentials", "personal-path", "error-output", "out-of-order", "not-run"):
            self.assertIn(rule, floor)
        self.assertIn("install-in-notebook", warn)
        self.assertIn("no-narrative", warn)
        self.assertNotIn(key, r.stdout)
        self.assertNotIn("hunter2pw", r.stdout)

    def test_secret_in_output(self):
        write(self.tmp / "nbs/leak.ipynb", notebook([
            ("markdown", "Setup", None, None),
            ("code", "print(os.environ['GITHUB_TOKEN'])", 1,
             [{"output_type": "stream", "name": "stdout", "text": "ghp_" + "a" * 36}]),
        ]))
        r, floor, _ = self.run_nb()
        self.assertEqual(r.returncode, 1)
        self.assertIn("secret-in-output", floor)

    def test_unreadable_and_usage(self):
        write(self.tmp / "nbs/broken.ipynb", "{not json")
        r, floor, _ = self.run_nb()
        self.assertEqual(r.returncode, 1)
        self.assertIn("unreadable", floor)
        (self.tmp / "nbs/broken.ipynb").unlink()
        write(self.tmp / "nbs/v3.ipynb", json.dumps({"nbformat": 3, "worksheets": [{"cells": []}]}))
        r, floor, warn = self.run_nb()
        self.assertEqual((r.returncode, floor), (0, set()))
        self.assertIn("old-format", warn)
        self.assertEqual(run([PY, "-I", NB]).returncode, 2)
        self.assertEqual(run([PY, "-I", NB, str(self.tmp / "missing")]).returncode, 2)


class DataCheckTest(TempDirCase):
    def dc(self, *args):
        return run([PY, "-I", DC, *map(str, args)])

    def test_diff_identical_within_tolerance(self):
        write(self.tmp / "a.csv", "id,amount,loaded_at\n1,10.0,2026-01-01\n2,20.5,2026-01-01\n")
        write(self.tmp / "b.csv", "id,amount,loaded_at\n2,20.5000000001,2026-02-01\n1,10,2026-02-01\n")
        r = self.dc("diff", self.tmp / "a.csv", self.tmp / "b.csv", "--key", "id", "--ignore", "loaded_at")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("identical", r.stdout)

    def test_diff_reports_what_changed(self):
        write(self.tmp / "a.csv", "id,region,amount\n1,eu,10\n2,us,20\n3,us,30\n")
        write(self.tmp / "b.csv", "id,region,amount,extra\n1,eu,11\n2,us,20\n2,us,20\n4,eu,5\n")
        r = self.dc("diff", self.tmp / "a.csv", self.tmp / "b.csv", "--key", "id")
        self.assertEqual(r.returncode, 1)
        for text in ("columns added: extra", "row count: 3 -> 4", "duplicate keys in new: 1",
                     "keys only in old: 1", "keys only in new: 1", "column `amount` changed in 1 row",
                     "total of `amount`"):
            self.assertIn(text, r.stdout)
        r = self.dc("diff", self.tmp / "a.csv", self.tmp / "b.csv", "--key", "id", "--no-examples")
        self.assertNotIn("e.g.", r.stdout)

    def test_diff_without_key(self):
        write(self.tmp / "a.csv", "x,y\n1,a\n2,b\n")
        write(self.tmp / "b.csv", "x,y\n2,b\n1,c\n")
        r = self.dc("diff", self.tmp / "a.csv", self.tmp / "b.csv")
        self.assertEqual(r.returncode, 1)
        self.assertIn("1 row(s) differ", r.stdout)

    def test_profile_never_prints_text_values(self):
        write(self.tmp / "p.csv", "email,amount\nann@example.com,5\n,7\nbob@example.com,\n")
        r = self.dc("profile", self.tmp / "p.csv")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("`email`: 1 empty", r.stdout)
        self.assertIn("sum 12", r.stdout)
        self.assertNotIn("example.com", r.stdout)

    def test_assert_headline_numbers_and_contracts(self):
        write(self.tmp / "r.csv", "order_id,amount\n1,10.25\n2,20\n3,1,000.5\n".replace("1,000.5", '"1,000.5"'))
        ok = self.dc("assert", self.tmp / "r.csv", "--rows", "3", "--unique", "order_id", "--not-null", "amount",
                     "--expect", "sum(amount)=1030.75", "--expect", "count=3", "--expect", "max(amount)=1000.5")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        bad = self.dc("assert", self.tmp / "r.csv", "--rows", "5:", "--expect", "sum(amount)=999",
                      "--expect", "amount=10.25")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("rows: expected 5:", bad.stdout)
        self.assertIn("sum(amount)=999: got 1030.75", bad.stdout)
        self.assertIn("needs a one-row file", bad.stdout)
        write(self.tmp / "one.csv", "total_revenue\n10432.18\n")
        self.assertEqual(self.dc("assert", self.tmp / "one.csv", "--expect", "total_revenue=10432.18").returncode, 0)

    def test_bad_usage(self):
        write(self.tmp / "r.csv", "a\n1\n")
        self.assertEqual(self.dc("assert", self.tmp / "missing.csv").returncode, 2)
        self.assertEqual(self.dc("assert", self.tmp / "r.csv", "--expect", "nonsense").returncode, 2)
        self.assertEqual(self.dc("assert", self.tmp / "r.csv", "--unique", "nope").returncode, 2)
        self.assertEqual(self.dc().returncode, 2)
