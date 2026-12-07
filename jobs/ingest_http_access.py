"""Sprint 2: ingest bronze -> silver cho http_access_log (Log Contract v1).

Doc JSONL o bronze/http_access/dt=YYYY-MM-DD/hour=HH/*.jsonl bang schema
CO DINH (khong suy schema tu du lieu), chuan hoa cach viet cac cot dang ma
(khoang trang, hoa/thuong), tach rieng dong khong hop le vao khu quarantine
voi MOT ly do cu the moi dong (malformed_json, missing_required,
bad_timestamp, invalid_enum, out_of_range, invariant_violation), khu trung
theo trace_id, parse `ts` thanh timestamp thuc de phuc vu windowed
processing, kiem tra lai tap sach roi ghi Parquet vao silver, partition
theo dt/hour (giong bronze) de query/prune hieu qua.

So lieu tung buoc lam sach ghi ra --dq-report (mac dinh
data/reports/dq_sim.json) de dua vao bao cao.

Chay tren cluster standalone qua script bao spark-submit (tu kem
--py-files features_common.py):

    ./scripts/submit.ps1 ingest_http_access.py        # Windows PowerShell
    ./scripts/submit.sh ingest_http_access.py         # Git Bash / Linux / macOS

Chi ingest lai mot vai partition cu the (idempotent - ghi de dung
partition do, khong dung den cac partition khac):

    ./scripts/submit.ps1 ingest_http_access.py --dt 2026-01-10 --hour 00,01
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone

from pyspark.sql import Column, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.functions import (
    col,
    current_timestamp,
    input_file_name,
    lit,
    struct,
    to_json,
    to_timestamp,
)
from pyspark.sql.types import StringType, StructField, StructType

from features_common import HTTP_ACCESS_LOG_SCHEMA, REPORTS_DIR, TS_PATTERN

CORRUPT_COL = "_corrupt_record"

# Gia tri hop le theo contracts/http_access_log.v1.schema.json (enum).
VALID_METHODS = ["GET", "POST", "PUT", "DELETE", "HEAD"]
VALID_EVENT_TYPES = ["view_article", "list_articles", "search", "login", "logout", "static_asset", "other"]
VALID_CACHE_STATUSES = ["HIT", "MISS"]
VALID_ANOMALY_LABELS = ["brute_force", "sqli", "scan", "ddos"]

# Thu tu uu tien khi mot dong vi pham nhieu dieu kien: moi dong chi nhan
# dung mot ly do, nen tong cac ly do = tong so dong bi loai (khong dem trung).
REJECT_REASONS = [
    "malformed_json",
    "missing_required",
    "bad_timestamp",
    "invalid_enum",
    "out_of_range",
    "invariant_violation",
]
STEP_LABELS = {
    "malformed_json": "Loai dong JSON hong",
    "missing_required": "Loai dong thieu truong bat buoc",
    "bad_timestamp": "Loai dong ts sai dinh dang",
    "invalid_enum": "Loai dong gia tri ngoai danh muc",
    "out_of_range": "Loai dong gia tri ngoai mien",
    "invariant_violation": "Loai dong vi pham is_anomaly <-> anomaly_label",
}

DEFAULT_BRONZE_PATH = "/opt/spark/data/bronze/http_access"
DEFAULT_SILVER_PATH = "/opt/spark/data/silver/http_access"
DEFAULT_REJECTED_PATH = "/opt/spark/data/silver/_rejected/http_access"


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bronze-path", default=DEFAULT_BRONZE_PATH, help="Thu muc goc bronze (chua dt=/hour=/*.jsonl).")
    p.add_argument("--silver-path", default=DEFAULT_SILVER_PATH, help="Thu muc goc silver de ghi Parquet.")
    p.add_argument("--rejected-path", default=DEFAULT_REJECTED_PATH, help="Thu muc quarantine cho dong khong hop le.")
    p.add_argument("--dt", default=None, help="Chi ingest cac ngay nay (phan cach boi dau phay, vi du 2026-01-10,2026-01-11). Bo qua = tat ca.")
    p.add_argument("--hour", default=None, help="Chi ingest cac gio nay (phan cach boi dau phay, vi du 00,01). Bo qua = tat ca.")
    p.add_argument(
        "--dq-report",
        default=f"{REPORTS_DIR}/dq_sim.json",
        help="File JSON so lieu lam sach. Duong dan hdfs:// thi khong ghi (driver chi ghi duoc file local).",
    )
    return p.parse_args(argv)


def normalize_exprs() -> dict[str, Column]:
    """Chuan hoa cach viet cac cot dang MA (khong doi y nghia).

    Khong dung path/user_agent: day la bang chung tan cong (payload SQLi co the
    chua khoang trang co nghia), sua chung la lam sai du lieu dau vao cua model.
    """
    return {
        "ts": F.trim(col("ts")),
        "ip": F.trim(col("ip")),
        "method": F.upper(F.trim(col("method"))),
        "cache_status": F.upper(F.trim(col("cache_status"))),
        "event_type": F.lower(F.trim(col("event_type"))),
        "anomaly_label": F.lower(F.trim(col("anomaly_label"))),
    }


def reject_reason_expr() -> Column:
    """Ly do loai dong (null = hop le). Chay SAU chuan hoa, dung lai o post-check."""
    required_cols = [f.name for f in HTTP_ACCESS_LOG_SCHEMA.fields if not f.nullable]
    missing = None
    for c in required_cols:
        missing = col(c).isNull() if missing is None else missing | col(c).isNull()

    enum_ok = (
        col("method").isin(VALID_METHODS)
        & col("event_type").isin(VALID_EVENT_TYPES)
        & col("cache_status").isin(VALID_CACHE_STATUSES)
        & (col("anomaly_label").isNull() | col("anomaly_label").isin(VALID_ANOMALY_LABELS))
    )
    range_ok = col("status_code").between(100, 599) & (col("latency_ms") >= 0) & (col("bytes_out") >= 0)
    invariant_ok = (col("is_anomaly") & col("anomaly_label").isNotNull()) | (
        ~col("is_anomaly") & col("anomaly_label").isNull()
    )
    # Cac nhanh sau "missing_required" chi chay khi moi cot bat buoc khac null,
    # nen enum_ok/range_ok/invariant_ok khong bao gio ra null (khong lot qua when).
    return (
        F.when(missing, lit("missing_required"))
        # Schema giu ts la chuoi; ts sai dinh dang lam event_time null ma truoc
        # day khong bao loi, va code downstream slice ts ra dt/hour.
        .when(to_timestamp(col("ts"), TS_PATTERN).isNull(), lit("bad_timestamp"))
        .when(~enum_ok, lit("invalid_enum"))
        .when(~range_ok, lit("out_of_range"))
        .when(~invariant_ok, lit("invariant_violation"))
    )


def main(argv=None) -> None:
    args = parse_args(argv)

    spark = SparkSession.builder.appName("http_access_ingest").getOrCreate()
    # Ghi de dung partition dt/hour duoc chon, khong dong tat ca cac
    # partition khac -> ingest lai mot khung gio cu the la an toan (idempotent).
    spark.conf.set("spark.sql.sources.partitionOverwriteMode", "dynamic")
    # Khong cho Spark tu suy kieu partition column: neu khong, "hour=00" bi
    # doc thanh so nguyen 0 va ghi lai thanh "hour=0", lam silver lech dinh
    # dang partition so voi bronze (mat so 0 dung dau).
    spark.conf.set("spark.sql.sources.partitionColumnTypeInference.enabled", "false")

    # Tao StructType moi thay vi .add(): .add() sua truc tiep schema dung chung
    # cua features_common (stream_detect.py cung import schema nay).
    schema_with_corrupt = StructType(
        HTTP_ACCESS_LOG_SCHEMA.fields + [StructField(CORRUPT_COL, StringType(), nullable=True)]
    )

    # Doc thang thu muc goc de Spark tu phat hien partition dt=/hour= tu ten
    # thu muc (Hive-style partition discovery) - vua co filter pruning, vua
    # khong can code song song logic parse duong dan.
    raw_df = (
        spark.read.schema(schema_with_corrupt)
        .option("columnNameOfCorruptRecord", CORRUPT_COL)
        .json(args.bronze_path)
    )

    if args.dt:
        wanted_dt = [d.strip() for d in args.dt.split(",") if d.strip()]
        raw_df = raw_df.filter(col("dt").isin(wanted_dt))
    if args.hour:
        wanted_hour = [h.strip() for h in args.hour.split(",") if h.strip()]
        raw_df = raw_df.filter(col("hour").isin(wanted_hour))

    # cache() bat buoc truoc khi filter chi tren _corrupt_record: Spark tu
    # Spark 2.3 cam query JSON/CSV thô ma CHI tham chieu cot noi bo nay khi
    # chua materialize DataFrame (xem AnalysisException lien quan).
    raw_df = raw_df.withColumn("source_file", input_file_name()).cache()
    total_read = raw_df.count()

    malformed_df = raw_df.filter(col(CORRUPT_COL).isNotNull()).withColumn(
        "reject_reason", lit("malformed_json")
    )
    parsed_df = raw_df.filter(col(CORRUPT_COL).isNull()).drop(CORRUPT_COL)

    # Schema JSON chi bat duoc sai KIEU. nullable=False cua StructType khong
    # duoc reader JSON enforce, nen field bat buoc bi thieu (null), gia tri
    # ngoai enum, so am, ts sai dinh dang va invariant is_anomaly <->
    # anomaly_label phai kiem tra tuong minh o day.
    contract_cols = [f.name for f in HTTP_ACCESS_LOG_SCHEMA.fields]
    norm = normalize_exprs()
    # eqNullSafe: null so voi null la "khong doi"; dung == thi ket qua null
    # va dong do khong duoc dem.
    changed = None
    for c, expr in norm.items():
        diff = ~col(c).eqNullSafe(expr)
        changed = diff if changed is None else changed | diff

    classified = (
        parsed_df
        # Giu ban GOC (truoc chuan hoa) cua dong de ghi vao quarantine: con
        # debug/sua va ingest lai duoc.
        .withColumn("_raw_json", to_json(struct(*contract_cols)))
        .withColumn("_normalized", changed)
        .withColumns(norm)
        .withColumn("reject_reason", reject_reason_expr())
    )

    stats = {
        row["reject_reason"]: (row["n"], row["n_norm"])
        for row in classified.groupBy("reject_reason")
        .agg(F.count(lit(1)).alias("n"), F.sum(col("_normalized").cast("int")).alias("n_norm"))
        .collect()
    }
    rejected_by_reason = {r: 0 for r in REJECT_REASONS}
    malformed_count = total_read - sum(n for n, _ in stats.values())
    rejected_by_reason["malformed_json"] = malformed_count
    for reason, (n, _) in stats.items():
        if reason is not None:
            rejected_by_reason[reason] = n
    normalized_rows = sum(nn or 0 for _, nn in stats.values())
    before_dedup = stats.get(None, (0, 0))[0]

    violation_df = classified.filter(col("reject_reason").isNotNull())
    good_df = (
        classified.filter(col("reject_reason").isNull())
        # Khu trung theo trace_id - ingest lai (rerun/retry) khong duoc tao ban ghi trung lap.
        .dropDuplicates(["trace_id"])
        .withColumn("event_time", to_timestamp(col("ts"), TS_PATTERN))
        .select(*contract_cols, "dt", "hour", "source_file", "event_time")
        .cache()
    )

    # Kiem tra lai tap sach truoc khi ghi: chay lai dung dieu kien hop le, them
    # event_time khong null va trace_id duy nhat. Sai o day la loi logic cua
    # job -> dung han, khong ghi silver ban.
    post = good_df.agg(
        F.count(lit(1)).alias("n"),
        F.countDistinct("trace_id").alias("n_distinct"),
        F.sum(reject_reason_expr().isNotNull().cast("int")).alias("violations"),
        F.sum(col("event_time").isNull().cast("int")).alias("null_event_time"),
    ).first()
    after_dedup = post["n"]
    post_check = {
        "violations": post["violations"] or 0,
        "null_event_time": post["null_event_time"] or 0,
        "duplicate_trace_id": post["n"] - post["n_distinct"],
    }
    if any(post_check.values()):
        raise RuntimeError(f"Kiem tra lai tap sach that bai, khong ghi silver: {post_check}")

    # repartition theo cot partition: moi thu muc dt/hour mot file, tranh
    # moi task ghi vao moi thu muc (small files problem).
    good_df.withColumn("ingested_at", current_timestamp()).repartition("dt", "hour").write.mode(
        "overwrite"
    ).partitionBy("dt", "hour").parquet(args.silver_path)

    rejected_df = malformed_df.select(
        CORRUPT_COL, "reject_reason", "source_file", "dt", "hour"
    ).unionByName(
        violation_df.select(col("_raw_json").alias(CORRUPT_COL), "reject_reason", "source_file", "dt", "hour")
    )
    # Luon ghi (ke ca rong) va dung overwrite STATIC: quarantine phan anh dung
    # lan chay gan nhat, khong con sot dong loi cu cua lan truoc da duoc sua.
    rejected_df.write.mode("overwrite").option("partitionOverwriteMode", "static").partitionBy(
        "dt", "hour"
    ).parquet(args.rejected_path)

    duplicate_count = before_dedup - after_dedup
    normal_count = good_df.filter(~col("is_anomaly")).count()
    anomaly_counts = {
        row["anomaly_label"]: row["count"]
        for row in good_df.filter(col("is_anomaly")).groupBy("anomaly_label").count().collect()
    }
    cache_hits = good_df.filter(col("cache_status") == "HIT").count()

    # Bang truoc/sau: moi dong bi loai chi tinh o dung mot buoc.
    steps = [{"step": "Doc bronze", "removed": 0, "rows_after": total_read}]
    rows = total_read - malformed_count
    steps.append({"step": STEP_LABELS["malformed_json"], "removed": malformed_count, "rows_after": rows})
    steps.append({"step": "Chuan hoa dinh dang (trim, hoa/thuong)", "removed": 0, "rows_after": rows})
    for reason in REJECT_REASONS[1:]:
        rows -= rejected_by_reason[reason]
        steps.append({"step": STEP_LABELS[reason], "removed": rejected_by_reason[reason], "rows_after": rows})
    rows -= duplicate_count
    steps.append({"step": "Khu trung theo trace_id", "removed": duplicate_count, "rows_after": rows})
    steps.append({"step": "Kiem tra lai tap sach", "removed": 0, "rows_after": rows})
    steps.append({"step": "Ghi silver", "removed": 0, "rows_after": after_dedup})

    report = {
        "input_path": args.bronze_path,
        "silver_path": args.silver_path,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rows_read": total_read,
        "steps": steps,
        "rejected_by_reason": rejected_by_reason,
        "rejected_total": sum(rejected_by_reason.values()),
        "normalized_rows": normalized_rows,
        "duplicates_removed": duplicate_count,
        "silver_rows": after_dedup,
        "post_check": post_check,
    }
    if not args.dq_report.startswith("hdfs://"):
        os.makedirs(os.path.dirname(args.dq_report), exist_ok=True)
        with open(args.dq_report, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"Da doc {total_read} dong tho tu {args.bronze_path}")
    print(f"  ghi vao silver: {after_dedup} dong -> {args.silver_path}")
    print(f"  trung lap (bo qua): {duplicate_count}")
    print(f"  chuan hoa (giu lai): {normalized_rows}")
    for reason in REJECT_REASONS:
        print(f"  reject - {reason}: {rejected_by_reason[reason]}")
    print(f"  kiem tra lai tap sach: {post_check}")
    print(f"  normal      : {normal_count}")
    for label in ("brute_force", "sqli", "scan", "ddos"):
        if anomaly_counts.get(label):
            print(f"  {label:12s}: {anomaly_counts[label]}")
    if after_dedup:
        print(f"  cache HIT ratio: {cache_hits}/{after_dedup} ({100 * cache_hits / after_dedup:.1f}%)")
    if not args.dq_report.startswith("hdfs://"):
        print(f"  bao cao dq: {args.dq_report}")

    spark.stop()


if __name__ == "__main__":
    main()
