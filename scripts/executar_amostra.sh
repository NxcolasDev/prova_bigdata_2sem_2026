#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source_dir="$root/data/amostra"
out="${1:-$root/resultados/amostra}"
run="$root/run.sh"

"$run" wordcount --input "$source_dir/titles.txt" --output "$out/wordcount.csv"
"$run" stream --input "$source_dir/events.jsonl" --output "$out/event_counts.csv"
"$run" nosql --input "$source_dir/products.json" --output "$out/catalog_query.json"
"$run" rdd --input "$source_dir/events.jsonl" --output "$out/revenue_by_user.csv"
"$run" sql --input "$source_dir" --output "$out/revenue_by_category.csv"
"$run" ml --input "$source_dir/features.parquet" --output "$out/ml_metrics.json"
"$run" nlp --input "$source_dir/reviews.jsonl" --output "$out/sentiment.csv"
"$run" dw --input "$out/revenue_by_category.csv" --output "$out/top_categories.csv"
"$run" viz --input "$out/top_categories.csv" --output "$out/dashboard_dataset.csv"
"$run" pipeline --input "$source_dir" --output "$out/pipeline_summary.json"

