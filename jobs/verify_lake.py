"""Dem so dong va so partition dt/hour cua tung tang trong ho du lieu (local hoac HDFS).

Dung lam bang chung cho pipeline HDFS: so lieu lay bang cach Spark doc lai chinh
duong dan da ghi, khong lay tu log cua job ghi.

Vi du:
  verify_lake.py --out /opt/spark/data/logs/verify_lake.json \
      --text raw_nasa=hdfs://namenode:9000/lake/raw/nasa \
      --parquet silver_nasa=hdfs://namenode:9000/lake/silver/nasa_access
"""
from __future__ import annotations

import argparse
import json
import os

from pyspark.sql import SparkSession
from pyspark.sql.utils import AnalysisException

PARTITION_COLUMNS = ("dt", "hour")


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--text", action="append", default=[], metavar="TEN=DUONG_DAN",
                   help="Doc bang spark.read.text (raw .gz, bronze JSONL): dem so dong van ban.")
    p.add_argument("--parquet", action="append", default=[], metavar="TEN=DUONG_DAN",
                   help="Doc Parquet (silver, gold): dem so dong va so partition dt/hour.")
    p.add_argument("--out", required=True, help="File JSON ket qua (duong dan local cua driver).")
    return p.parse_args(argv)


def split_item(item: str) -> tuple[str, str]:
    name, sep, path = item.partition("=")
    if not sep or not name or not path:
        raise SystemExit(f"Tham so sai dinh dang TEN=DUONG_DAN: {item}")
    return name, path


def main(argv=None) -> None:
    args = parse_args(argv)
    spark = SparkSession.builder.appName("verify_lake").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    # Giu "00" thay vi 0 de so partition dem dung nhu ten thu muc.
    spark.conf.set("spark.sql.sources.partitionColumnTypeInference.enabled", "false")
    results: dict[str, dict] = {}
    for item in args.text:
        name, path = split_item(item)
        rows = spark.read.text(path).count()
        results[name] = {"path": path, "format": "text", "rows": rows}
        print(f"LAKE {name}: {rows} dong ({path})", flush=True)
    for item in args.parquet:
        name, path = split_item(item)
        try:
            df = spark.read.parquet(path)
        except AnalysisException as exc:
            # Quarantine rong: partitionBy voi 0 dong chi ghi _SUCCESS, Spark khong suy duoc schema.
            if "UNABLE_TO_INFER_SCHEMA" not in str(exc) and "Unable to infer schema" not in str(exc):
                raise
            results[name] = {"path": path, "format": "parquet", "rows": 0, "note": "khong co file du lieu"}
            print(f"LAKE {name}: 0 dong, thu muc rong ({path})", flush=True)
            continue
        parts = [c for c in PARTITION_COLUMNS if c in df.columns]
        entry = {"path": path, "format": "parquet", "rows": df.count()}
        if parts:
            entry["partition_columns"] = parts
            entry["partitions"] = df.select(*parts).distinct().count()
        results[name] = entry
        print(f"LAKE {name}: {entry['rows']} dong, {entry.get('partitions', '-')} partition ({path})", flush=True)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    spark.stop()


if __name__ == "__main__":
    main()
