"""Validated Silver and business Gold, for Glue 4.0 and local Spark."""
import argparse
import sys
from time import monotonic

from pyspark.sql import SparkSession, Window, functions as F, types as T


EVENT_FIELDS = ("event_id", "user_id", "product_id", "event_type", "price", "ts")
RAW_SCHEMA = T.StructType(
    [T.StructField(name, T.StringType()) for name in EVENT_FIELDS]
    + [T.StructField("_corrupt_record", T.StringType())]
)
EVENT_DOMAIN = ("view", "add_to_cart", "purchase")


def read_events(spark, may_have_json):
    files = spark.read.text(may_have_json).select(F.col("value").alias("payload"))
    return files.select(
        "payload", F.from_json("payload", RAW_SCHEMA, {"mode": "PERMISSIVE"}).alias("event")
    ).select("payload", "event.*")


def validate_events(raw):
    typed = raw.select(
        "payload", "_corrupt_record",
        F.trim("event_id").alias("event_id"),
        F.expr("try_cast(user_id as bigint)").alias("user_id"),
        F.expr("try_cast(product_id as bigint)").alias("product_id"),
        F.col("event_type"),
        F.expr("try_cast(price as decimal(20,2))").alias("price"),
        F.expr("try_cast(ts as bigint)").alias("ts"),
        F.col("price").alias("raw_price"),
    )
    missing = F.col("event_id").isNull() | (F.col("event_id") == "")
    negative_price = F.col("raw_price").rlike(r"^\s*-(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\s*$")
    reason = (
        F.when(F.col("_corrupt_record").isNotNull() | F.trim("payload").isin("", "null"),
               "json_invalido")
        .when(missing, "event_id_ausente")
        .when(F.col("user_id").isNull(), "user_id_invalido")
        .when(F.col("product_id").isNull(), "product_id_invalido")
        .when(F.col("ts").isNull(), "ts_invalido")
        .when(F.col("event_type").isNull() | ~F.col("event_type").isin(*EVENT_DOMAIN),
              "event_type_invalido")
        .when(F.col("price").isNull() | negative_price, "price_invalido")
    )
    return typed.select("payload", *EVENT_FIELDS, reason.alias("motivo"))


def deduplicate(valid):
    group = Window.partitionBy("event_id").orderBy(
        "ts", "user_id", "product_id", "event_type", "price", "payload")
    ranked = valid.withColumn("occurrence", F.row_number().over(group))
    kept = ranked.where(F.col("occurrence") == 1).select(*EVENT_FIELDS)
    rejected = ranked.where(F.col("occurrence") > 1).select(
        "event_id", "payload", F.lit("event_id_duplicado").alias("motivo"))
    return kept, rejected


def execute(spark, raw, output):
    raw, output = raw.rstrip("/"), output.rstrip("/")
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    started = monotonic()
    validated = validate_events(read_events(spark, f"{raw}/events.jsonl"))
    valid = validated.where(F.col("motivo").isNull()).drop("motivo")
    silver, duplicates = deduplicate(valid)
    quarantine = validated.where(F.col("motivo").isNotNull()).select("event_id", "payload", "motivo")
    quarantine.unionByName(duplicates).write.mode("overwrite").parquet(f"{output}/quarentena/events")
    silver.write.mode("overwrite").parquet(f"{output}/silver/events")
    print(f"silver_seconds={monotonic() - started:.2f}", flush=True)

    events = spark.read.parquet(f"{output}/silver/events")
    catalog = spark.read.parquet(f"{raw}/products.parquet").select(
        F.col("product_id").cast("long").alias("product_id"), "category")
    purchases = events.where(F.col("event_type") == "purchase").join(catalog, "product_id")
    revenue = purchases.groupBy("category").agg(F.sum("price").alias("revenue"))
    revenue.coalesce(1).write.mode("overwrite").parquet(f"{output}/gold/revenue_by_category")
    daily = (events.withColumn("event_date", F.to_date(F.from_unixtime("ts")))
             .groupBy("event_date", "event_type").agg(F.count("*").alias("event_count")))
    daily.coalesce(1).write.mode("overwrite").parquet(f"{output}/gold/events_by_day")
    print(f"etl_seconds={monotonic() - started:.2f}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--RAW_PATH", required=True)
    parser.add_argument("--OUTPUT_PATH", required=True)
    parser.add_argument("--local", action="store_true")
    args, _ = parser.parse_known_args()
    if args.local:
        session = (SparkSession.builder.master("local[2]").appName("MercadoFacil ETL")
                   .config("spark.sql.shuffle.partitions", "8")
                   .config("spark.ui.enabled", "false").getOrCreate())
        job = None
    else:
        from awsglue.context import GlueContext
        from awsglue.job import Job
        from awsglue.utils import getResolvedOptions
        from pyspark import SparkContext

        context = GlueContext(SparkContext.getOrCreate())
        session = context.spark_session
        glue_args = getResolvedOptions(sys.argv, ["JOB_NAME"])
        job = Job(context)
        job.init(glue_args["JOB_NAME"], glue_args)

    session.sparkContext.setLogLevel("WARN")
    try:
        execute(session, args.RAW_PATH, args.OUTPUT_PATH)
        if job is not None:
            job.commit()
    finally:
        if args.local:
            session.stop()


if __name__ == "__main__":
    main()

