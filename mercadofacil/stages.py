import csv
import json
import os
import sqlite3
from collections import Counter
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory


def json_lines(path):
    with path.open(encoding="utf-8") as source:
        for line in source:
            yield json.loads(line, parse_float=Decimal)


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def write_json(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n",
                    encoding="utf-8")


@contextmanager
def spark_session():
    from pyspark.sql import SparkSession

    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    session = (SparkSession.builder.master(os.environ.get("SPARK_MASTER", "local[2]"))
               .appName("MercadoFacil").config("spark.ui.enabled", "false")
               .config("spark.sql.shuffle.partitions", "4").getOrCreate())
    session.sparkContext.setLogLevel("WARN")
    try:
        yield session
    finally:
        session.stop()


def wordcount(source, target, spark):
    lines = spark.sparkContext.textFile(str(source.resolve()))
    mapped = lines.flatMap(str.split).map(lambda token: (token, 1))
    reduced = mapped.reduceByKey(lambda left, right: left + right)
    ordered = reduced.sortBy(lambda pair: (-pair[1], pair[0]))
    write_csv(target, ("word", "count"), ordered.toLocalIterator())


def stream(source, target):
    import reactivex as rx
    from reactivex import operators as ops

    def count_event(counts, event):
        counts[event["event_type"]] += 1
        return counts

    counts = rx.from_iterable(json_lines(source)).pipe(
        ops.reduce(count_event, seed=Counter())
    ).run()
    write_csv(target, ("event_type", "count"), sorted(counts.items()))


def parse_catalog(raw):
    return [
        {"product_id": int(doc["product_id"]), "category": doc["category"],
         "brand": doc["brand"], "price": float(doc["price"]), "title": doc["title"]}
        for doc in json.loads(raw)
    ]


def print_catalog(documents):
    return json.dumps(documents, ensure_ascii=False, allow_nan=False)


def nosql(source, target):
    docs = parse_catalog(source.read_text(encoding="utf-8"))
    with sqlite3.connect(":memory:") as store:
        store.execute("CREATE TABLE catalog (document TEXT NOT NULL CHECK (json_valid(document)))")
        store.executemany("INSERT INTO catalog VALUES (?)",
                          ((json.dumps(doc, ensure_ascii=False),) for doc in docs))
        results = dict(store.execute("""
            SELECT json_extract(document, '$.category') AS category, COUNT(*)
            FROM catalog GROUP BY category ORDER BY category
        """))
    write_json(target, results)


def rdd(source, target, spark):
    events = spark.sparkContext.textFile(str(source.resolve())).map(
        lambda line: json.loads(line, parse_float=Decimal))
    revenue = (events.filter(lambda event: event["event_type"] == "purchase")
               .map(lambda event: (int(event["user_id"]), Decimal(event["price"])))
               .reduceByKey(lambda left, right: left + right).sortByKey())
    write_csv(target, ("user_id", "revenue"),
              ((user, f"{value:.2f}") for user, value in revenue.toLocalIterator()))


def sql(source, target, spark):
    for name in ("events", "products"):
        spark.read.parquet(str(source.resolve() / f"{name}.parquet")).createOrReplaceTempView(name)
    revenue = spark.sql("""
        SELECT p.category, SUM(CAST(e.price AS DECIMAL(28, 10))) AS revenue
        FROM events e INNER JOIN products p ON e.product_id = p.product_id
        WHERE e.event_type = 'purchase'
        GROUP BY p.category ORDER BY p.category
    """)
    write_csv(target, ("category", "revenue"),
              ((row.category, f"{row.revenue:.2f}") for row in revenue.toLocalIterator()))


def ml(source, target):
    import numpy as np
    import pyarrow.parquet as pq
    from sklearn.metrics import accuracy_score
    from sklearn.model_selection import train_test_split
    from sklearn.tree import DecisionTreeClassifier

    columns = ["price", "price_ratio", "user_bucket"]
    data = pq.read_table(source, columns=columns + ["converteu"])
    features = np.column_stack([data[name].to_numpy() for name in columns])
    labels = data["converteu"].to_numpy()
    x_train, x_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.3, random_state=42, shuffle=True)
    model = DecisionTreeClassifier(random_state=42).fit(x_train, y_train)
    write_json(target, {"accuracy": round(accuracy_score(y_test, model.predict(x_test)), 4)})


POSITIVE = set("excelente adorei recomendo otima rapida satisfeito perfeito funcionou bem gostei muito bastante super qualidade".split())
NEGATIVE = set("pessimo quebrou nao ruim defeito horrivel decepcionado fraco perda".split())


def nlp(source, target):
    results = []
    for review in json_lines(source):
        tokens = review["text"].split()
        score = sum((token in POSITIVE) - (token in NEGATIVE) for token in tokens)
        results.append((review["review_id"], len(tokens),
                        "pos" if score > 0 else "neg" if score < 0 else "neu"))
    write_csv(target, ("review_id", "tokens", "sentiment"), sorted(results))


def dw(source, target):
    top = sorted(csv_rows(source),
                 key=lambda row: (-Decimal(row["revenue"]), row["category"]))[:5]
    write_csv(target, ("category", "revenue", "rank"),
              ((row["category"], f'{Decimal(row["revenue"]):.2f}', rank)
               for rank, row in enumerate(top, 1)))


def viz(source, target):
    rows = sorted(csv_rows(source), key=lambda row: int(row["rank"]))
    total = sum(Decimal(row["revenue"]) for row in rows)
    write_csv(target, ("category", "revenue", "rank", "pct_share"),
              ((row["category"], f"{revenue:.2f}", int(row["rank"]),
                f"{revenue * 100 / total if total else 0:.2f}")
               for row in rows for revenue in (Decimal(row["revenue"]),)))


def pipeline(source, target, spark):
    with TemporaryDirectory(prefix="mercadofacil-") as work:
        outputs = Path(work)
        wordcount(source / "titles.txt", outputs / "wordcount.csv", spark)
        stream(source / "events.jsonl", outputs / "event_counts.csv")
        nosql(source / "products.json", outputs / "catalog_query.json")
        rdd(source / "events.jsonl", outputs / "revenue_by_user.csv", spark)
        sql(source, outputs / "revenue_by_category.csv", spark)
        ml(source / "features.parquet", outputs / "ml_metrics.json")
        nlp(source / "reviews.jsonl", outputs / "sentiment.csv")
        dw(outputs / "revenue_by_category.csv", outputs / "top_categories.csv")
        viz(outputs / "top_categories.csv", outputs / "dashboard_dataset.csv")

        counts = Counter(row["sentiment"] for row in csv_rows(outputs / "sentiment.csv"))
        categories = [row["category"] for row in csv_rows(outputs / "top_categories.csv")]
        write_json(target, {
            "event_counts": {row["event_type"]: int(row["count"])
                             for row in csv_rows(outputs / "event_counts.csv")},
            "products_por_categoria": json.loads((outputs / "catalog_query.json").read_text(encoding="utf-8")),
            "usuarios_com_receita": len(csv_rows(outputs / "revenue_by_user.csv")),
            "categorias_ranqueadas": categories,
            "top_category": categories[0] if categories else None,
            "ml_accuracy": json.loads((outputs / "ml_metrics.json").read_text())["accuracy"],
            "sentiment_counts": {label: counts[label] for label in ("neg", "neu", "pos")},
        })

