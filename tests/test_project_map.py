import json

from helpers import PY, TempDirCase, run, script, write

MAP = script("skills", "overseer", "scripts", "project_map.py")


class ProjectMapTest(TempDirCase):
    def setUp(self):
        super().setUp()
        write(self.tmp / "package.json", json.dumps({"dependencies": {"next": "15"},
                                                     "scripts": {"test": "vitest run", "lint": "eslint .", "dev": "next dev", "typecheck": "tsc --noEmit"}}))
        write(self.tmp / "pnpm-lock.yaml", "")
        write(self.tmp / "app/page.tsx", "export default function P() {}\n")
        write(self.tmp / "app/(shop)/cart/page.tsx", "export default function P() {}\n")
        write(self.tmp / "app/api/orders/route.ts", "export async function POST() {}\n")
        write(self.tmp / "server/index.js", "app.get('/health', h)\nrouter.post(\"/webhooks/stripe\", h)\n")
        write(self.tmp / "prisma/schema.prisma", "model User {\n id Int\n}\nmodel Order {\n id Int\n}\n")
        write(self.tmp / "db/001.sql", "create table invoices (id int);\n")
        write(self.tmp / ".env.example", "DATABASE_URL=postgres://user:supersecretvalue@host/db\n")
        write(self.tmp / "lib/pay.ts", "const k = process.env.STRIPE_SECRET_KEY\n")
        write(self.tmp / "team/.keep", "")

    def build(self):
        r = run([PY, "-I", MAP, str(self.tmp)])
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads((self.tmp / ".overseer/project-map.json").read_text())

    def test_structure(self):
        m = self.build()
        kinds = {c["kind"]: c["run"] for c in m["commands"]}
        self.assertEqual(kinds["test"], "pnpm test")
        self.assertEqual(kinds["typecheck"], "pnpm typecheck")
        paths = {(r["method"], r["path"]) for r in m["routes"]}
        for expected in {("PAGE", "/"), ("PAGE", "/cart"), ("API", "/api/orders"), ("GET", "/health"), ("POST", "/webhooks/stripe")}:
            self.assertIn(expected, paths)
        self.assertEqual({x["name"] for x in m["data"]["models"]}, {"User", "Order"})
        self.assertEqual([t["name"] for t in m["data"]["sql_tables"]], ["invoices"])
        self.assertEqual(m["env"]["declared"], ["DATABASE_URL"])
        self.assertEqual(m["env"]["used_but_undeclared"], ["STRIPE_SECRET_KEY"])
        self.assertTrue((self.tmp / "team/PROJECT-MAP.md").exists())

    def test_never_records_env_values(self):
        self.build()
        for f in (self.tmp / ".overseer/project-map.json", self.tmp / "team/PROJECT-MAP.md"):
            self.assertNotIn("supersecretvalue", f.read_text())

    def test_freshness(self):
        self.assertEqual(run([PY, "-I", MAP, str(self.tmp), "--check"]).returncode, 1)
        self.build()
        self.assertEqual(run([PY, "-I", MAP, str(self.tmp), "--check"]).returncode, 0)
        self.assertIn("fresh", run([PY, "-I", MAP, str(self.tmp), "--if-stale"]).stdout)
        write(self.tmp / "app/new/page.tsx", "x\n")
        self.assertEqual(run([PY, "-I", MAP, str(self.tmp), "--check"]).returncode, 1)
        self.assertIn("project map:", run([PY, "-I", MAP, str(self.tmp), "--if-stale"]).stdout)

    def test_skips_dependencies(self):
        write(self.tmp / "node_modules/x/app/page.tsx", "x\n")
        m = self.build()
        self.assertFalse(any("node_modules" in r["file"] for r in m["routes"]))


class DataProjectMapTest(TempDirCase):
    def setUp(self):
        super().setUp()
        write(self.tmp / "requirements.txt", "dbt-bigquery==1.9\napache-airflow\npolars\n")
        write(self.tmp / "analytics/dbt_project.yml", "name: 'shop'\nmodel-paths: [\"models\"]\n")
        write(self.tmp / "analytics/profiles.yml", "shop:\n  outputs:\n    prod:\n      keyfile: SECRET-KEYFILE-PATH\n")
        write(self.tmp / "analytics/models/staging/stg_orders.sql", "select 1\n")
        write(self.tmp / "analytics/models/staging/stg_customers.sql", "select 1\n")
        write(self.tmp / "analytics/models/marts/fct_orders.sql", "select 1\n")
        write(self.tmp / "analytics/models/staging/_sources.yml",
              "version: 2\nsources:\n  - name: shopify\n    tables:\n      - name: orders\n  - name: stripe\n"
              "models:\n  - name: stg_orders\n    columns:\n      - name: order_id\n        tests:\n          - unique\n          - not_null\n")
        write(self.tmp / "analytics/tests/assert_no_negative_totals.sql", "select * from x where total < 0\n")
        write(self.tmp / "dags/orders.py", "from airflow import DAG\nwith DAG(dag_id='daily_orders') as dag:\n    pass\n")
        write(self.tmp / "assets.py", "import dagster\n@dagster.asset\ndef raw_orders():\n    pass\n")
        write(self.tmp / "notebooks/churn.ipynb", "{}")
        write(self.tmp / "team/.keep", "")

    def test_data_work(self):
        r = run([PY, "-I", MAP, str(self.tmp)])
        self.assertEqual(r.returncode, 0, r.stderr)
        m = json.loads((self.tmp / ".overseer/project-map.json").read_text())
        for tag in ("dbt", "airflow", "notebooks", "data", "warehouse-profile"):
            self.assertIn(tag, m["stack"])
        dw = m["data_work"]
        p = dw["dbt"][0]
        self.assertEqual((p["name"], p["path"], p["models"]), ("shop", "analytics", 3))
        self.assertEqual(p["layers"], {"staging": 2, "marts": 1})
        self.assertEqual(p["sources"], ["shopify", "stripe"])
        self.assertEqual((p["generic_tests"], p["singular_tests"], p["adapters"]), (2, 1, ["bigquery"]))
        self.assertEqual(dw["airflow_dags"], ["daily_orders"])
        self.assertEqual(dw["dagster"], ["raw_orders"])
        self.assertEqual(dw["notebooks"], ["notebooks/churn.ipynb"])
        runs = {c["kind"]: c["run"] for c in m["commands"]}
        self.assertEqual(runs["data:build"], "cd analytics && dbt build")
        text = (self.tmp / "team/PROJECT-MAP.md").read_text()
        self.assertIn("## Data work", text)
        for f in (self.tmp / ".overseer/project-map.json", self.tmp / "team/PROJECT-MAP.md"):
            self.assertNotIn("SECRET-KEYFILE-PATH", f.read_text())
