"""Substitute scale generator. The supplied sample is never rewritten."""
import argparse
import json
import random
from contextlib import ExitStack
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


CATEGORIES = ("audio", "casa", "esporte", "games", "informatica", "livros", "moda")
EVENT_TYPES = ("view", "add_to_cart", "purchase")
REVIEWS = (
    "pessimo produto quebrou e perdeu a utilidade",
    "ruim entrega rapida mas veio com defeito",
    "produto esperado para o preco",
    "gostei muito funciona bem",
    "excelente qualidade adorei recomendo",
)
EVENTS = pa.schema([
    ("event_id", pa.string()), ("user_id", pa.int64()), ("product_id", pa.int64()),
    ("event_type", pa.string()), ("price", pa.float64()), ("ts", pa.int64()),
])
FEATURES = pa.schema([
    ("event_id", pa.string()), ("price", pa.float64()), ("price_ratio", pa.float64()),
    ("event_type_idx", pa.int64()), ("user_bucket", pa.int64()), ("converteu", pa.int64()),
])


def generate(folder, seed, volume):
    rng = random.Random(seed)
    folder.mkdir(parents=True, exist_ok=True)
    count_products = min(2500, max(7, volume // 40))
    products = []
    for index in range(count_products):
        category = CATEGORIES[index % len(CATEGORIES)]
        brand = f"Marca {index % 13:02d}"
        products.append({
            "product_id": 2000 + index, "category": category, "brand": brand,
            "price": round(rng.uniform(12, 2450), 2), "title": f"{category} {brand} {index:04d}",
        })
    (folder / "products.json").write_text(json.dumps(products) + "\n", encoding="utf-8")
    (folder / "titles.txt").write_text("".join(p["title"] + "\n" for p in products), encoding="utf-8")
    pq.write_table(pa.Table.from_pylist(products), folder / "products.parquet")
    with (folder / "reviews.jsonl").open("w", encoding="utf-8", newline="\n") as target:
        for index in range(max(1, volume // 25)):
            rating = rng.randint(1, 5)
            text = REVIEWS[rating - 1] if rng.random() > 0.14 else rng.choice(REVIEWS)
            review = {"review_id": f"rev-{index:012d}", "product_id": rng.choice(products)["product_id"],
                      "rating": rating, "text": text}
            target.write(json.dumps(review) + "\n")

    with ExitStack() as stack:
        events_file = stack.enter_context((folder / "events.jsonl").open("w", encoding="utf-8", newline="\n"))
        events_parquet = stack.enter_context(pq.ParquetWriter(folder / "events.parquet", EVENTS))
        features_parquet = stack.enter_context(pq.ParquetWriter(folder / "features.parquet", FEATURES))
        for base in range(0, volume, 50000):
            events, features = [], []
            for index in range(base, min(volume, base + 50000)):
                product = rng.choice(products)
                event_type = rng.choices(EVENT_TYPES, (65, 22, 13))[0]
                user = 1000 + rng.randrange(max(8, min(250000, volume // 3)))
                price = round(product["price"] * rng.uniform(0.78, 1.08), 2)
                event_id = f"evt-{index:012d}"
                events.append({
                    "event_id": event_id, "user_id": user, "product_id": product["product_id"],
                    "event_type": event_type, "price": price, "ts": 1704067200 + index * 2,
                })
                features.append({
                    "event_id": event_id, "price": price, "price_ratio": price / product["price"],
                    "event_type_idx": EVENT_TYPES.index(event_type), "user_bucket": user % 128,
                    "converteu": int(event_type == "purchase"),
                })
            events_file.writelines(json.dumps(row, separators=(",", ":")) + "\n" for row in events)
            events_parquet.write_table(pa.Table.from_pylist(events, EVENTS))
            features_parquet.write_table(pa.Table.from_pylist(features, FEATURES))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--volume", type=int, default=5_000_000)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    if args.volume < 1:
        parser.error("--volume deve ser positivo")
    if args.saida.resolve().is_relative_to(Path(__file__).resolve().parents[2] / "data/amostra"):
        parser.error("a amostra original é protegida")
    generate(args.saida, args.seed, args.volume)

