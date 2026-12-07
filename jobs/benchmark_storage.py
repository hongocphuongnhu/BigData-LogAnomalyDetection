"""Do thoi gian truy van tren log mo phong: JSONL so voi Parquet, Spark SQL so voi DataFrame,
loc partition (pruning) so voi loc theo event_time.

Truy van chuan: dem request va loi theo gio va nhom ma trang thai, ket thuc bang collect() bang nho.
Moi bien the: 1 lan khoi dong (khong tinh) + N lan do, luan phien thu tu hai bien the giua cac luot.
Khong cache; clearCache truoc moi lan do. Do bang time.perf_counter() tu luc tao truy van
(gom ca spark.read va liet ke file) toi khi collect() xong.

Chi mang tinh minh hoa: 1 may, 1 worker, cac container khac van chay.

  ./scripts/submit.sh benchmark_storage.py
  ./scripts/submit.sh benchmark_storage.py --runs 5 --bronze /opt/spark/data/bronze/demo_sim \
      --silver /opt/spark/data/silver/demo_sim
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import statistics
import time
from typing import Callable

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

from features_common import HDFS_ROOT, HTTP_ACCESS_LOG_SCHEMA, REPORTS_DIR, TS_PATTERN

PRUNE_HOUR = "12"

# Cung mot cau SQL cho moi bien the; chi doi view nguon va menh de WHERE.
SQL_BENCH = """
SELECT date_trunc('hour', event_time) AS hour_ts,
       CASE WHEN status_code >= 500 THEN '5xx'
            WHEN status_code >= 400 THEN '4xx'
            WHEN status_code >= 300 THEN '3xx'
            ELSE '2xx' END                                    AS status_class,
       COUNT(*)                                               AS requests,
       SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END)    AS errors
FROM {view}
{where}
GROUP BY 1, 2
"""


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--bronze", default=f"{HDFS_ROOT}/bronze/demo_sim")
    p.add_argument("--silver", default=f"{HDFS_ROOT}/silver/demo_sim")
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--csv-out", default=f"{REPORTS_DIR}/benchmark.csv")
    p.add_argument("--summary-out", default=f"{REPORTS_DIR}/benchmark_summary.json")
    p.add_argument("--pipeline-json", default=f"{REPORTS_DIR}/hdfs_pipeline.json",
                   help="Lay dung luong tang bronze/silver da ghi o phien 02 (neu co).")
    return p.parse_args(argv)


def class_expr() -> F.Column:
    s = F.col("status_code")
    return (F.when(s >= 500, "5xx").when(s >= 400, "4xx").when(s >= 300, "3xx").otherwise("2xx"))


def path_bytes(spark: SparkSession, path: str) -> int:
    jvm = spark.sparkContext._jvm
    hpath = jvm.org.apache.hadoop.fs.Path(path)
    fs = hpath.getFileSystem(spark.sparkContext._jsc.hadoopConfiguration())
    return int(fs.getContentSummary(hpath).getLength())


def main(argv=None) -> None:
    args = parse_args(argv)
    spark = SparkSession.builder.appName("benchmark_storage").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    spark.conf.set("spark.sql.sources.partitionColumnTypeInference.enabled", "false")
    print(f"INPUT bronze={args.bronze} silver={args.silver}", flush=True)

    # Chon ngay co hour=12 bang chinh partition pruning (re, chay truoc khi do).
    prune_dt = sorted(r.dt for r in spark.read.parquet(args.silver).where(F.col("hour") == PRUNE_HOUR)
                      .select("dt").distinct().collect())[0]
    ts_from = f"{prune_dt} {PRUNE_HOUR}:00:00"
    ts_to = f"{prune_dt} {int(PRUNE_HOUR) + 1:02d}:00:00"
    where_partition = f"WHERE dt = '{prune_dt}' AND hour = '{PRUNE_HOUR}'"
    where_event_time = f"WHERE event_time >= TIMESTAMP '{ts_from}' AND event_time < TIMESTAMP '{ts_to}'"

    def sql_on(view_builder: Callable[[], DataFrame], where: str = "") -> Callable[[], list]:
        def run() -> list:
            view_builder().createOrReplaceTempView("bench_src")
            return spark.sql(SQL_BENCH.format(view="bench_src", where=where)).collect()
        return run

    def bronze_df() -> DataFrame:
        # Schema co dinh (khong de Spark suy schema); ts la chuoi nen JSON phai parse lai thoi gian.
        return (spark.read.schema(HTTP_ACCESS_LOG_SCHEMA).json(args.bronze)
                .withColumn("event_time", F.to_timestamp("ts", TS_PATTERN)))

    def silver_df() -> DataFrame:
        return spark.read.parquet(args.silver)

    def dataframe_api() -> list:
        return (silver_df()
                .groupBy(F.date_trunc("hour", "event_time").alias("hour_ts"), class_expr().alias("status_class"))
                .agg(F.count(F.lit(1)).alias("requests"),
                     F.sum((F.col("status_code") >= 400).cast("long")).alias("errors"))
                .collect())

    comparisons = {
        "format": {"bronze_jsonl": sql_on(bronze_df), "silver_parquet": sql_on(silver_df)},
        "api": {"spark_sql": sql_on(silver_df), "dataframe_api": dataframe_api},
        "partition_filter": {"partition_pruning": sql_on(silver_df, where_partition),
                             "event_time_scan": sql_on(silver_df, where_event_time)},
    }

    records: list[dict] = []
    results_equal: dict[str, bool] = {}
    result_rows: dict[str, int] = {}
    for comp, variants in comparisons.items():
        names = list(variants)
        warm = {}
        for name in names:
            spark.catalog.clearCache()
            warm[name] = sorted(tuple(r) for r in variants[name]())
        # Hai bien the phai cho cung ket qua, neu khong thi so do khong so sanh duoc.
        results_equal[comp] = warm[names[0]] == warm[names[1]]
        result_rows[comp] = len(warm[names[0]])
        for run in range(1, args.runs + 1):
            order = names if run % 2 else names[::-1]
            for name in order:
                spark.catalog.clearCache()
                t0 = time.perf_counter()
                variants[name]()
                secs = time.perf_counter() - t0
                records.append({"comparison": comp, "variant": name, "run": run, "seconds": round(secs, 4)})
                print(f"BENCH {comp} {name} run={run} {secs:.3f}s", flush=True)

    with open(args.csv_out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["comparison", "variant", "run", "seconds"])
        writer.writeheader()
        writer.writerows(records)

    medians: dict[str, dict] = {}
    for comp, variants in comparisons.items():
        med = {name: statistics.median(r["seconds"] for r in records
                                       if r["comparison"] == comp and r["variant"] == name)
               for name in variants}
        slow, fast = max(med, key=med.get), min(med, key=med.get)
        medians[comp] = {"median_seconds": med, "slower": slow, "faster": fast,
                         "ratio_slow_over_fast": round(med[slow] / med[fast], 3),
                         "results_equal": results_equal[comp], "result_rows": result_rows[comp]}

    layer_du = None
    if os.path.exists(args.pipeline_json):
        with open(args.pipeline_json, encoding="utf-8") as fh:
            layer_du = {k: v.get("bytes") for k, v in json.load(fh).get("hdfs_du", {}).items()}

    sc = spark.sparkContext
    summary = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "note": ("Do tren 1 may, 1 worker Spark standalone, replication HDFS 1; chi mang tinh minh hoa, "
                 "khong phai benchmark chuan. Bien the event_time_scan van duoc Parquet bo qua row group "
                 "nho thong ke min/max, nhung phai liet ke va mo footer cua moi file o moi partition."),
        "cluster": {"master": sc.master, "default_parallelism": sc.defaultParallelism,
                    "executor_memory": sc.getConf().get("spark.executor.memory", "mac dinh"),
                    "shuffle_partitions": spark.conf.get("spark.sql.shuffle.partitions")},
        "inputs": {"bronze_jsonl": args.bronze, "silver_parquet": args.silver},
        "dataset_bytes": {"bronze_jsonl": path_bytes(spark, args.bronze),
                          "silver_parquet": path_bytes(spark, args.silver)},
        "hdfs_layer_bytes_from_pipeline": layer_du,
        "protocol": {"warmup_runs": 1, "measured_runs": args.runs, "cache": "khong cache, clearCache moi lan",
                     "order": "luan phien thu tu hai bien the giua cac luot",
                     "timer": "time.perf_counter tu luc tao truy van toi khi collect xong"},
        "partition_filter": {"dt": prune_dt, "hour": PRUNE_HOUR,
                             "where_partition": where_partition, "where_event_time": where_event_time},
        "sql": SQL_BENCH.strip(),
        "comparisons": medians,
    }
    b, s = summary["dataset_bytes"]["bronze_jsonl"], summary["dataset_bytes"]["silver_parquet"]
    summary["dataset_bytes"]["ratio_bronze_over_silver"] = round(b / s, 2)
    with open(args.summary_out, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)

    if not all(results_equal.values()):
        raise RuntimeError(f"Hai bien the cho ket qua khac nhau: {results_equal}")
    print("BENCHMARK OK " + " ".join(
        f"{c}: {m['faster']} nhanh hon {m['ratio_slow_over_fast']}x" for c, m in medians.items()), flush=True)
    spark.stop()


if __name__ == "__main__":
    main()
