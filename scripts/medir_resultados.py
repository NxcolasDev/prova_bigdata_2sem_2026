import argparse
import csv
from collections import Counter
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from mercadofacil.stages import json_lines


def evaluate_model(features_path, limit):
    feature_names = ["price", "price_ratio", "user_bucket"]
    parquet = pq.ParquetFile(features_path)
    columns = feature_names + ["converteu"]
    if limit:
        batch = next(parquet.iter_batches(batch_size=limit, columns=columns))
        data = pa.Table.from_batches([batch])
    else:
        data = parquet.read(columns=columns)
    x = np.column_stack([data[name].to_numpy() for name in feature_names])
    y = data["converteu"].to_numpy()
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.3, random_state=42, shuffle=True)
    for name, model in (("baseline", DummyClassifier(strategy="most_frequent")),
                        ("arvore", DecisionTreeClassifier(random_state=42))):
        predicted = model.fit(x_train, y_train).predict(x_test)
        print(name, f"{accuracy_score(y_test, predicted):.4f}",
              confusion_matrix(y_test, predicted, labels=[0, 1]).tolist())
    print("ml_rows", len(y), "class_training", sorted(Counter(y_train).items()))


def describe(raw, sentiment, lake, ml_limit, skip_ml):
    print("bytes", {file.name: file.stat().st_size for file in sorted(raw.iterdir()) if file.is_file()})
    if lake:
        lines = pq.read_table(lake / "gold/events_by_day").to_pylist()
        counts = Counter()
        for row in lines:
            counts[row["event_type"]] += row["event_count"]
        print("gold_counts", dict(sorted(counts.items())))
        print("gold_dates", min(r["event_date"] for r in lines), max(r["event_date"] for r in lines))
        print("quarentena", pq.read_table(lake / "quarentena/events").num_rows)
        print("silver", pq.read_table(lake / "silver/events", columns=["event_id"]).num_rows)
        revenue = sorted(pq.read_table(lake / "gold/revenue_by_category").to_pylist(),
                         key=lambda row: (-row["revenue"], row["category"]))
        print("gold_revenue", revenue, "total", sum(row["revenue"] for row in revenue))
    with sentiment.open(encoding="utf-8", newline="") as source:
        records = csv.DictReader(source)
        by_id = {row["review_id"]: row["sentiment"] for row in records}
    ratings = Counter((review["rating"], by_id[review["review_id"]])
                      for review in json_lines(raw / "reviews.jsonl"))
    print("rating_por_sentimento", [(rating, [ratings[rating, s] for s in ("neg", "neu", "pos")])
                                    for rating in range(1, 6)])
    if not skip_ml:
        evaluate_model(raw / "features.parquet", ml_limit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", required=True, type=Path)
    parser.add_argument("--sentiment", required=True, type=Path)
    parser.add_argument("--lake", type=Path)
    parser.add_argument("--ml-limit", type=int)
    parser.add_argument("--sem-ml", action="store_true")
    args = parser.parse_args()
    describe(args.raw, args.sentiment, args.lake, args.ml_limit, args.sem_ml)

