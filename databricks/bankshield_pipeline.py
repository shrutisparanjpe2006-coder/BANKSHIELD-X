# Databricks notebook source
# BANKSHIELD X — PySpark Bronze / Silver / Gold pipeline
# Upload this file as a Databricks notebook.
# Update INPUT_PATH and OUTPUT_BASE for your workspace/Unity Catalog Volume.

from pyspark.sql import functions as F
from pyspark.sql.types import *
from pyspark.sql.window import Window

# COMMAND ----------
# Configure these paths for your Databricks workspace.
INPUT_PATH = "/Volumes/<catalog>/<schema>/<volume>/banking_events.csv"
OUTPUT_BASE = "/Volumes/<catalog>/<schema>/<volume>/bankshield_output"

# COMMAND ----------
# Bronze: ingest source telemetry. In a real deployment, minimise/redact sensitive
# fields at the collection boundary before data reaches the lakehouse.
raw = (spark.read.option("header", True).option("inferSchema", True).csv(INPUT_PATH)
       .withColumn("_ingested_at", F.current_timestamp()))
(raw.write.format("delta").mode("overwrite").save(f"{OUTPUT_BASE}/bronze_events"))

# COMMAND ----------
# Silver: normalise and validate.
bronze = spark.read.format("delta").load(f"{OUTPUT_BASE}/bronze_events")
silver = (bronze
    .withColumn("failed_login_count", F.col("failed_login_count").cast("int"))
    .withColumn("records_accessed", F.col("records_accessed").cast("int"))
    .withColumn("hour_of_day", F.col("hour_of_day").cast("int"))
    .withColumn("unknown_device", (F.col("device_status") == "unknown").cast("int"))
    .withColumn("event_timestamp", F.to_timestamp("event_timestamp"))
    .dropDuplicates(["event_id"])
    .filter(F.col("event_id").isNotNull())
)
(silver.write.format("delta").mode("overwrite").save(f"{OUTPUT_BASE}/silver_events"))

# COMMAND ----------
# Gold: explainable rule-based risk summary for the SOC.
silver = spark.read.format("delta").load(f"{OUTPUT_BASE}/silver_events")
gold = (silver
    .withColumn("risk_score",
        F.least(F.lit(100),
            (F.when(F.col("failed_login_count") >= 5, 35).otherwise(0) +
             F.when(F.col("records_accessed") >= 1000, 35).otherwise(0) +
             F.when(F.col("unknown_device") == 1, 20).otherwise(0) +
             F.when(F.col("hour_of_day") <= 5, 10).otherwise(0)).cast("double")))
    .withColumn("severity",
        F.when(F.col("risk_score") >= 75, "CRITICAL")
         .when(F.col("risk_score") >= 50, "HIGH")
         .when(F.col("risk_score") >= 30, "MODERATE")
         .otherwise("LOW"))
)
(gold.write.format("delta").mode("overwrite").save(f"{OUTPUT_BASE}/gold_threat_events"))

# COMMAND ----------
display(gold.groupBy("severity").count().orderBy(F.desc("count")))

# COMMAND ----------
display(gold.orderBy(F.desc("risk_score")).limit(25))
