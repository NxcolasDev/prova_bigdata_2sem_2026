"""Verificação de ponta a ponta das regras de rejeição."""
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[1]


def run():
    with TemporaryDirectory(prefix="mercadofacil-etl-") as workspace:
        directory = Path(workspace)
        raw, lake = directory / "raw", directory / "lake"
        raw.mkdir()
        shutil.copy(ROOT / "data/amostra/products.parquet", raw)
        category = pq.read_table(raw / "products.parquet").to_pylist()[0]["category"]
        event = {"event_id": "unique", "user_id": 1036, "product_id": 2000,
                 "event_type": "purchase", "price": 19.99, "ts": 1704067200}
        records = [
            event, dict(event, price=99, ts=1704067201), dict(event, event_id=None),
            dict(event, event_id="user", user_id="foo"),
            dict(event, event_id="product", product_id=None),
            dict(event, event_id="date", ts="2024-01-01"),
            dict(event, event_id="type", event_type="click"),
            dict(event, event_id="price", price=-0.001),
        ]
        (raw / "events.jsonl").write_text(
            "\n".join([*(json.dumps(row) for row in records), "invalid JSON"]) + "\n",
            encoding="utf-8")
        subprocess.run([sys.executable, str(ROOT / "aws-lab/job/etl.py"), "--local",
                        "--RAW_PATH", str(raw), "--OUTPUT_PATH", str(lake)],
                       check=True, timeout=180, env={**os.environ, "SPARK_LOCAL_IP": "127.0.0.1"})
        reasons = Counter(pq.read_table(lake / "quarentena/events")["motivo"].to_pylist())
        assert reasons == dict.fromkeys(("json_invalido", "event_id_ausente", "user_id_invalido",
                                         "product_id_invalido", "ts_invalido", "event_type_invalido",
                                         "price_invalido", "event_id_duplicado"), 1), reasons
        assert pq.read_table(lake / "silver/events").num_rows == 1
        assert pq.read_table(lake / "gold/revenue_by_category").to_pylist() == [
            {"category": category, "revenue": Decimal("19.99")}]
        daily = pq.read_table(lake / "gold/events_by_day").to_pylist()
        assert len(daily) == 1 and daily[0]["event_count"] == 1 and daily[0]["event_type"] == "purchase"
        print("ETL verificado: 1 evento aceito, 8 rejeições, 2 tabelas gold.")


if __name__ == "__main__":
    run()

