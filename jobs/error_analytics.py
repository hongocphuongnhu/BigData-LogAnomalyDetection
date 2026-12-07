"""Thong ke loi HTTP bang Spark SQL tren silver (NASA + mo phong), kem doi chung DataFrame va RDD.

Bo sung cho mo hinh KMeans (cap IP) mot phat hien bat thuong cap he thong: gio co ty le
loi tang dot bien (z-score cua error_rate trong cung nguon).

Vi du (mac dinh doc/ghi tren HDFS):
  ./scripts/submit.sh error_analytics.py
  ./scripts/submit.sh error_analytics.py --nasa-silver /opt/spark/data/silver/nasa_access \
      --sim-silver /opt/spark/data/silver/demo_sim --gold-out /opt/spark/data/gold/error_stats

Ket qua:
  - Parquet: <gold-out>/<bang>
  - CSV nho (module csv, khong dung Spark CSV vi no tao thu muc part-file): <report-dir>/<bang>.csv
  - JSON tong hop: --summary-json (cau SQL, ket qua doi chung, gio dot bien, ty le loi tong)
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
from operator import add

from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F

from features_common import HDFS_ROOT, REPORTS_DIR

COMMON_COLUMNS = ["source", "event_time", "ip", "method", "path", "status_code", "bytes_out"]
SIM_EXTRA_COLUMNS = ["anomaly_label", "cache_status", "latency_ms"]

SPIKE_Z = 3.0
SPIKE_MIN_REQUESTS = 50
TOP_N = 10
# So sanh SQL va DataFrame sau khi lam tron: hai plan co the cong so thuc theo thu tu khac nhau.
COMPARE_DECIMALS = 9

# ---------------------------------------------------------------------------
# Cau SQL: de thanh hang chuoi co ten de bao cao trich nguyen van.
# ---------------------------------------------------------------------------

SQL_STATUS_SUMMARY = """
SELECT source,
       COUNT(*)                                                   AS requests,
       SUM(CASE WHEN status_code BETWEEN 200 AND 299 THEN 1 ELSE 0 END) AS status_2xx,
       SUM(CASE WHEN status_code BETWEEN 300 AND 399 THEN 1 ELSE 0 END) AS status_3xx,
       SUM(CASE WHEN status_code BETWEEN 400 AND 499 THEN 1 ELSE 0 END) AS status_4xx,
       SUM(CASE WHEN status_code >= 500 THEN 1 ELSE 0 END)              AS status_5xx,
       SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) / COUNT(*)   AS error_rate
FROM logs_all
GROUP BY source
ORDER BY source
"""

SQL_HOURLY_ERRORS = f"""
WITH hourly AS (
    SELECT source,
           date_trunc('hour', event_time)                                   AS hour_ts,
           COUNT(*)                                                         AS requests,
           SUM(CASE WHEN status_code BETWEEN 400 AND 499 THEN 1 ELSE 0 END) AS errors_4xx,
           SUM(CASE WHEN status_code >= 500 THEN 1 ELSE 0 END)              AS errors_5xx
    FROM logs_all
    GROUP BY source, date_trunc('hour', event_time)
),
rated AS (
    SELECT *, (errors_4xx + errors_5xx) / requests AS error_rate
    FROM hourly
),
scored AS (
    SELECT *,
           (error_rate - AVG(error_rate) OVER w) / STDDEV(error_rate) OVER w AS z_score
    FROM rated
    WINDOW w AS (PARTITION BY source)
)
SELECT *, (z_score >= {SPIKE_Z} AND requests >= {SPIKE_MIN_REQUESTS}) AS is_spike
FROM scored
ORDER BY source, hour_ts
"""

SQL_TOP_404_PATHS = f"""
SELECT source, rank, path, hits
FROM (
    SELECT source, path, COUNT(*) AS hits,
           ROW_NUMBER() OVER (PARTITION BY source ORDER BY COUNT(*) DESC, path) AS rank
    FROM logs_all
    WHERE status_code = 404
    GROUP BY source, path
)
WHERE rank <= {TOP_N}
ORDER BY source, rank
"""

SQL_TOP_ERROR_IPS = f"""
SELECT source, rank, ip, requests, errors, error_rate
FROM (
    SELECT source, ip,
           COUNT(*)                                            AS requests,
           SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS errors,
           SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) / COUNT(*) AS error_rate,
           ROW_NUMBER() OVER (PARTITION BY source
                              ORDER BY SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) DESC, ip) AS rank
    FROM logs_all
    GROUP BY source, ip
)
WHERE rank <= {TOP_N}
ORDER BY source, rank
"""

SQL_TOP_5XX_PATHS = f"""
SELECT source, rank, path, hits
FROM (
    SELECT source, path, COUNT(*) AS hits,
           ROW_NUMBER() OVER (PARTITION BY source ORDER BY COUNT(*) DESC, path) AS rank
    FROM logs_all
    WHERE status_code >= 500
    GROUP BY source, path
)
WHERE rank <= {TOP_N}
ORDER BY source, rank
"""

SQL_BY_LABEL = """
SELECT coalesce(anomaly_label, 'normal')                                 AS label,
       COUNT(*)                                                          AS requests,
       COUNT(DISTINCT ip)                                                AS ips,
       AVG(CASE WHEN status_code BETWEEN 400 AND 499 THEN 1 ELSE 0 END)  AS rate_4xx,
       AVG(CASE WHEN status_code = 401 THEN 1 ELSE 0 END)                AS rate_401,
       AVG(CASE WHEN status_code >= 500 THEN 1 ELSE 0 END)               AS rate_5xx,
       AVG(CASE WHEN cache_status = 'MISS' THEN 1 ELSE 0 END)            AS cache_miss_rate,
       AVG(latency_ms)                                                   AS avg_latency_ms
FROM logs_sim
GROUP BY coalesce(anomaly_label, 'normal')
ORDER BY requests DESC
"""

SQL_STATUS_COUNT_NASA = """
SELECT status_code, COUNT(*) AS n
FROM logs_nasa
GROUP BY status_code
"""

TABLE_SQL = {
    "status_summary": SQL_STATUS_SUMMARY,
    "hourly_errors": SQL_HOURLY_ERRORS,
    "top_404_paths": SQL_TOP_404_PATHS,
    "top_error_ips": SQL_TOP_ERROR_IPS,
    "top_5xx_paths": SQL_TOP_5XX_PATHS,
    "by_label": SQL_BY_LABEL,
}


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nasa-silver", default=f"{HDFS_ROOT}/silver/nasa_access")
    p.add_argument("--sim-silver", default=f"{HDFS_ROOT}/silver/demo_sim")
    p.add_argument("--gold-out", default=f"{HDFS_ROOT}/gold/error_stats")
    p.add_argument("--report-dir", default=f"{REPORTS_DIR}/error_stats",
                   help="Thu muc CSV nho (duong dan local cua driver).")
    p.add_argument("--summary-json", default=f"{REPORTS_DIR}/error_stats.json")
    return p.parse_args(argv)


def hourly_errors_dataframe(logs_all: DataFrame) -> DataFrame:
    """Ban DataFrame API cua SQL_HOURLY_ERRORS, de doi chung voi ban Spark SQL."""
    is_4xx = F.col("status_code").between(400, 499).cast("long")
    is_5xx = (F.col("status_code") >= 500).cast("long")
    w = Window.partitionBy("source")
    return (
        logs_all.groupBy("source", F.date_trunc("hour", "event_time").alias("hour_ts"))
        .agg(F.count(F.lit(1)).alias("requests"),
             F.sum(is_4xx).alias("errors_4xx"),
             F.sum(is_5xx).alias("errors_5xx"))
        .withColumn("error_rate", (F.col("errors_4xx") + F.col("errors_5xx")) / F.col("requests"))
        .withColumn("z_score",
                    (F.col("error_rate") - F.avg("error_rate").over(w)) / F.stddev("error_rate").over(w))
        .withColumn("is_spike", (F.col("z_score") >= SPIKE_Z) & (F.col("requests") >= SPIKE_MIN_REQUESTS))
    )


def round_doubles(df: DataFrame) -> DataFrame:
    return df.select([
        F.round(F.col(name), COMPARE_DECIMALS).alias(name) if dtype == "double" else F.col(name)
        for name, dtype in df.dtypes
    ])


def compare_sql_dataframe(sql_df: DataFrame, api_df: DataFrame) -> dict:
    a = round_doubles(sql_df)
    b = round_doubles(api_df.select(sql_df.columns))
    rows_sql, rows_api = a.count(), b.count()
    only_sql = a.exceptAll(b).count()
    only_api = b.exceptAll(a).count()
    return {
        "rows_sql": rows_sql,
        "rows_dataframe": rows_api,
        "only_in_sql": only_sql,
        "only_in_dataframe": only_api,
        "equal": rows_sql == rows_api and only_sql == 0 and only_api == 0,
    }


def compare_rdd_sql(spark: SparkSession, logs_nasa: DataFrame) -> dict:
    by_rdd = dict(
        logs_nasa.select("status_code").rdd
        .map(lambda r: (r.status_code, 1))
        .reduceByKey(add)
        .collect()
    )
    by_sql = {r.status_code: r.n for r in spark.sql(SQL_STATUS_COUNT_NASA).collect()}
    mismatched = sorted(
        str(code) for code in set(by_rdd) | set(by_sql) if by_rdd.get(code) != by_sql.get(code)
    )
    return {
        "status_codes": len(by_sql),
        "total_rdd": sum(by_rdd.values()),
        "total_sql": sum(by_sql.values()),
        "mismatched_codes": mismatched,
        "counts": {str(k): by_sql[k] for k in sorted(by_sql, key=lambda c: (c is None, c))},
        "equal": not mismatched,
    }


def to_jsonable(value):
    if isinstance(value, (dt.datetime, dt.date)):
        return value.isoformat()
    return value


def write_csv(path: str, columns: list[str], rows: list) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([to_jsonable(row[c]) for c in columns])


def main(argv=None) -> None:
    args = parse_args(argv)
    spark = SparkSession.builder.appName("error_analytics").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    # date_trunc('hour') theo UTC, giong cach chia partition hour cua silver.
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    spark.conf.set("spark.sql.sources.partitionColumnTypeInference.enabled", "false")
    print(f"INPUT nasa={args.nasa_silver} sim={args.sim_silver}", flush=True)
    print(f"OUTPUT gold={args.gold_out} reports={args.report_dir}", flush=True)

    nasa = spark.read.parquet(args.nasa_silver).withColumn("source", F.lit("nasa")).select(COMMON_COLUMNS)
    sim = (spark.read.parquet(args.sim_silver).withColumn("source", F.lit("sim"))
           .select(COMMON_COLUMNS + SIM_EXTRA_COLUMNS))
    nasa.createOrReplaceTempView("logs_nasa")
    sim.createOrReplaceTempView("logs_sim")
    logs_all = nasa.unionByName(sim.select(COMMON_COLUMNS))
    logs_all.createOrReplaceTempView("logs_all")
    print("SCHEMA logs_all:", flush=True)
    logs_all.printSchema()

    os.makedirs(args.report_dir, exist_ok=True)
    collected: dict[str, list] = {}
    for name, sql in TABLE_SQL.items():
        df = spark.sql(sql)
        df.write.mode("overwrite").parquet(f"{args.gold_out}/{name}")
        # Doc lai tu Parquet vua ghi: khong tinh lai cau SQL lan hai tren silver.
        rows = spark.read.parquet(f"{args.gold_out}/{name}").select(df.columns).collect()
        # Doc Parquet khong giu ORDER BY: sap lai tren driver (bang nho).
        rows.sort(key=(lambda r: -r.requests) if name == "by_label" else (lambda r: (r[0], r[1])))
        write_csv(os.path.join(args.report_dir, f"{name}.csv"), df.columns, rows)
        collected[name] = rows
        print(f"TABLE {name}: {len(rows)} dong", flush=True)

    sql_vs_df = compare_sql_dataframe(spark.sql(SQL_HOURLY_ERRORS), hourly_errors_dataframe(logs_all))
    print(f"CHECK sql_vs_dataframe: {sql_vs_df}", flush=True)
    rdd_vs_sql = compare_rdd_sql(spark, nasa)
    print(f"CHECK rdd_vs_sql: equal={rdd_vs_sql['equal']} codes={rdd_vs_sql['status_codes']} "
          f"total={rdd_vs_sql['total_sql']}", flush=True)

    summary_rows = {r.source: r.asDict() for r in collected["status_summary"]}
    spikes: dict[str, list] = {}
    hourly_count: dict[str, int] = {}
    for r in collected["hourly_errors"]:
        hourly_count[r.source] = hourly_count.get(r.source, 0) + 1
        if r.is_spike:
            spikes.setdefault(r.source, []).append({
                "hour": to_jsonable(r.hour_ts), "requests": r.requests,
                "errors_4xx": r.errors_4xx, "errors_5xx": r.errors_5xx,
                "error_rate": r.error_rate, "z_score": r.z_score,
            })
    for items in spikes.values():
        items.sort(key=lambda s: -s["z_score"])

    summary = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "inputs": {"nasa": args.nasa_silver, "sim": args.sim_silver},
        "gold_out": args.gold_out,
        "spike_rule": {"z_score_min": SPIKE_Z, "requests_min": SPIKE_MIN_REQUESTS,
                       "z_score": "(error_rate - AVG) / STDDEV_SAMP trong cung source"},
        "status_summary": summary_rows,
        "overall_error_rate": {s: v["error_rate"] for s, v in summary_rows.items()},
        "hours": hourly_count,
        "spike_hours": {s: spikes.get(s, []) for s in summary_rows},
        "spike_count": {s: len(spikes.get(s, [])) for s in summary_rows},
        "sql_vs_dataframe_equal": sql_vs_df["equal"],
        "sql_vs_dataframe": sql_vs_df,
        "rdd_vs_sql_equal": rdd_vs_sql["equal"],
        "rdd_vs_sql": rdd_vs_sql,
        "sql": {name: sql.strip() for name, sql in {**TABLE_SQL, "status_count_nasa": SQL_STATUS_COUNT_NASA}.items()},
    }
    with open(args.summary_json, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2, default=to_jsonable)

    # Doi chung sai nghia la mot trong hai cach tinh co loi: dung job, khong de so lieu sai lot vao bao cao.
    if not sql_vs_df["equal"]:
        raise RuntimeError(f"Bang hourly_errors: Spark SQL khac DataFrame API: {sql_vs_df}")
    if not rdd_vs_sql["equal"]:
        raise RuntimeError(f"Dem status_code NASA: RDD khac Spark SQL: {rdd_vs_sql['mismatched_codes']}")

    print("ERROR_ANALYTICS OK " + " ".join(
        f"{s}: requests={v['requests']} error_rate={v['error_rate']:.4f} spikes={len(spikes.get(s, []))}"
        for s, v in summary_rows.items()), flush=True)
    spark.stop()


if __name__ == "__main__":
    main()
