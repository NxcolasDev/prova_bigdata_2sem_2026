import concurrent.futures
import csv
import json
import subprocess
import tempfile
import time
import unittest
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from mercadofacil.api import make_server
from mercadofacil.stages import parse_catalog, print_catalog


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data/amostra"


class CatalogTests(unittest.TestCase):
    def test_round_trip(self):
        raw = '[{"title":"Café","product_id":"2000","category":"casa","brand":"M","price":"2.30"}]'
        parsed = parse_catalog(raw)
        self.assertEqual(parse_catalog(print_catalog(parsed)), parsed)
        self.assertEqual(list(parsed[0]), ["product_id", "category", "brand", "price", "title"])
        self.assertIs(type(parsed[0]["product_id"]), int)
        self.assertIs(type(parsed[0]["price"]), float)


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="mercadofacil test ")
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)

    def run_stage(self, stage, source, filename):
        target = self.work / filename
        subprocess.run([str(ROOT / "run.sh"), stage, "--input", str(source),
                        "--output", str(target)], cwd=self.work, check=True, timeout=180)
        return target

    def test_sample_and_standalone(self):
        from decimal import Decimal

        events = [json.loads(line, parse_float=Decimal)
                  for line in (SAMPLE / "events.jsonl").read_text().splitlines()]
        products = json.loads((SAMPLE / "products.json").read_text())
        category_from_id = {p["product_id"]: p["category"] for p in products}
        category_revenue = Counter()
        user_revenue = Counter()
        for event in events:
            if event["event_type"] == "purchase":
                user_revenue[event["user_id"]] += event["price"]
                category_revenue[category_from_id[event["product_id"]]] += event["price"]
        expected_top = sorted(category_revenue, key=lambda k: (-category_revenue[k], k))[:5]

        def rows(path):
            with path.open(encoding="utf-8", newline="") as file:
                return list(csv.DictReader(file))

        titles = Counter((SAMPLE / "titles.txt").read_text(encoding="utf-8").split())
        titles_path = self.work / "titles input.txt"
        titles_path.write_bytes((SAMPLE / "titles.txt").read_bytes())
        words = rows(self.run_stage("wordcount", titles_path, "wordcount.csv"))
        self.assertEqual([(r["word"], int(r["count"])) for r in words],
                         sorted(titles.items(), key=lambda pair: (-pair[1], pair[0])))
        counts = rows(self.run_stage("stream", SAMPLE / "events.jsonl", "event_counts.csv"))
        self.assertEqual([(r["event_type"], int(r["count"])) for r in counts],
                         sorted(Counter(e["event_type"] for e in events).items()))
        catalog = self.run_stage("nosql", SAMPLE / "products.json", "catalog.json")
        self.assertEqual(json.loads(catalog.read_text()), Counter(category_from_id.values()))
        users = rows(self.run_stage("rdd", SAMPLE / "events.jsonl", "users.csv"))
        self.assertEqual([(int(r["user_id"]), r["revenue"]) for r in users],
                         [(k, f"{v:.2f}") for k, v in sorted(user_revenue.items())])
        revenue = self.run_stage("sql", SAMPLE, "revenue_by_category.csv")
        self.assertEqual([(r["category"], r["revenue"]) for r in rows(revenue)],
                         [(k, f"{v:.2f}") for k, v in sorted(category_revenue.items())])
        top = self.run_stage("dw", revenue, "top_categories.csv")
        dashboard = self.run_stage("viz", top, "dashboard_dataset.csv")
        self.assertEqual([r["category"] for r in rows(top)], expected_top)
        total = sum(category_revenue[k] for k in expected_top)
        self.assertEqual([r["pct_share"] for r in rows(dashboard)],
                         [f"{category_revenue[k] * 100 / total:.2f}" for k in expected_top])
        accuracy = self.run_stage("ml", SAMPLE / "features.parquet", "ml_metrics.json")
        reviews = rows(self.run_stage("nlp", SAMPLE / "reviews.jsonl", "sentiment.csv"))

        summary = json.loads(self.run_stage("pipeline", SAMPLE, "pipeline_summary.json").read_text())
        sentiments = Counter(r["sentiment"] for r in reviews)
        self.assertEqual(summary, {
            "event_counts": Counter(e["event_type"] for e in events),
            "products_por_categoria": Counter(category_from_id.values()),
            "usuarios_com_receita": len(user_revenue),
            "categorias_ranqueadas": expected_top,
            "top_category": expected_top[0],
            "ml_accuracy": json.loads(accuracy.read_text())["accuracy"],
            "sentiment_counts": {key: sentiments[key] for key in ("neg", "neu", "pos")},
        })

    def test_chain_edge_cases(self):
        category = self.work / "revenue.csv"
        category.write_text("category,revenue\nZ,1.00\nA,1.00\nB,0.00\n")
        top = self.run_stage("dw", category, "top.csv")
        self.assertEqual(top.read_text(), "category,revenue,rank\nA,1.00,1\nZ,1.00,2\nB,0.00,3\n")
        top.write_text("category,revenue,rank\nZ,0.00,2\nA,0.00,1\n")
        self.assertEqual(self.run_stage("viz", top, "viz.csv").read_text(),
                         "category,revenue,rank,pct_share\nA,0.00,1,0.00\nZ,0.00,2,0.00\n")
        outcome = subprocess.run([str(ROOT / "run.sh"), "stream", "--input", str(self.work),
                                  "--output", str(self.work / "invalid.csv")],
                                 capture_output=True, timeout=10)
        self.assertNotEqual(outcome.returncode, 0)

    def test_api_process_and_concurrent_queries(self):
        (self.work / "revenue_by_category.csv").write_text("category,revenue\nModa,2.00\nÁudio,3.00\n", encoding="utf-8")
        (self.work / "top_categories.csv").write_text("category,revenue,rank\nÁudio,3.00,1\n", encoding="utf-8")
        (self.work / "dashboard_dataset.csv").write_text(
            "category,revenue,rank,pct_share\nÁudio,3.00,1,100.00\n", encoding="utf-8")
        (self.work / "pipeline_summary.json").write_text('{"top_category":"Áudio"}', encoding="utf-8")
        with make_server(self.work, 0) as socket_probe:
            port = socket_probe.server_port
        process = subprocess.Popen([str(ROOT / "run.sh"), "api", "--input", str(self.work),
                                    "--port", str(port)], cwd=self.work,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def stop():
            process.terminate()
            process.wait(timeout=10)
        self.addCleanup(stop)

        def get(path, method="GET"):
            request = Request(f"http://127.0.0.1:{port}{path}", method=method)
            try:
                response = urlopen(request, timeout=4)
            except HTTPError as error:
                response = error
            with response:
                return response.status, json.load(response)

        deadline = time.monotonic() + 30
        while True:
            try:
                self.assertEqual(get("/health"), (200, {"status": "ok"}))
                break
            except OSError:
                if time.monotonic() >= deadline or process.poll() is not None:
                    raise
                time.sleep(0.05)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            responses = list(pool.map(get, ["/receita-por-categoria/%C3%81udio"] * 12))
        self.assertEqual(responses, [(200, {"category": "Áudio", "revenue": "3.00"})] * 12)
        self.assertEqual(get("/receita-por-categoria")[1][0]["category"], "Moda")
        self.assertEqual(get("/top-categorias"),
                         (200, [{"category": "Áudio", "revenue": "3.00", "rank": 1, "pct_share": "100.00"}]))
        self.assertEqual(get("/resumo"), (200, {"top_category": "Áudio"}))
        for path in ("/inexistente", "/receita-por-categoria/inexistente"):
            status, payload = get(path)
            self.assertEqual(status, 404)
            self.assertIn("erro", payload)
        status, payload = get("/health", "POST")
        self.assertEqual(status, 405)
        self.assertIn("erro", payload)


if __name__ == "__main__":
    unittest.main()

