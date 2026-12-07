"""Ve hinh thoi gian truy van tu data/reports/benchmark.csv (do jobs/benchmark_storage.py ghi).

Chay tren HOST:

    python analysis/benchmark_figure.py

Ghi data/reports/figures/benchmark.png (style chung: analysis/vizstyle.py).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import vizstyle as vs

REPO_ROOT = Path(__file__).resolve().parent.parent
REPORTS = REPO_ROOT / "data" / "reports"

PANELS = [
    ("format", "Định dạng lưu trữ", {"bronze_jsonl": "JSONL, bronze", "silver_parquet": "Parquet, silver"}),
    ("api", "API trên Parquet", {"spark_sql": "Spark SQL", "dataframe_api": "DataFrame API"}),
    ("partition_filter", "Lọc 1 giờ trên Parquet",
     {"partition_pruning": "Lọc theo partition", "event_time_scan": "Lọc theo event_time"}),
]


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", type=Path, default=REPORTS / "benchmark.csv")
    p.add_argument("--summary", type=Path, default=REPORTS / "benchmark_summary.json")
    p.add_argument("--out", type=Path, default=REPORTS / "figures")
    args = p.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    vs.apply()

    df = pd.read_csv(args.csv)
    summary = json.loads(args.summary.read_text(encoding="utf-8"))
    n_runs = df["run"].nunique()

    fig, axes = plt.subplots(1, len(PANELS), figsize=(12, 3.8))
    for ax, (comp, title, labels) in zip(axes, PANELS):
        names = list(labels)
        info = summary["comparisons"][comp]
        for y, name in enumerate(names):
            secs = df[(df["comparison"] == comp) & (df["variant"] == name)]["seconds"]
            color = vs.SERIES[0] if name == info["faster"] else vs.SERIES[1]
            med = info["median_seconds"][name]
            ax.barh(y, med, height=0.55, **vs.bar_kwargs(color))
            # Cac lan do rieng le: thay duoc do dao dong, khong chi trung vi.
            ax.scatter(secs, [y] * len(secs), color=vs.INK, s=10, zorder=3, alpha=0.6)
            ax.annotate(f"{vs.vn(med, 2)} s", (max(med, secs.max()), y), xytext=(5, 0),
                        textcoords="offset points", va="center", fontsize=8, color=vs.INK_2)
        ax.set_yticks(range(len(names)), [labels[n] for n in names])
        ax.invert_yaxis()
        ax.set_xlim(0, df[df["comparison"] == comp]["seconds"].max() * 1.35)
        ax.set_xlabel("Thời gian truy vấn, giây")
        ax.grid(axis="y", visible=False)
        ax.set_title(f"{title}, chênh {vs.vn(info['ratio_slow_over_fast'], 2)} lần", fontsize=10, pad=6)

    rows = 1065283
    fig.suptitle("Thời gian truy vấn đếm request và lỗi theo giờ, nhóm mã trạng thái", x=0.01, ha="left",
                 fontsize=12, fontweight="semibold", color=vs.INK)
    fig.text(0.01, 0.875,
             f"{vs.vn(rows)} dòng log mô phỏng trên HDFS, cột là trung vị {n_runs} lần đo, chấm là từng lần đo, "
             f"1 máy, 1 worker {summary['cluster']['default_parallelism']} lõi, chỉ mang tính minh họa",
             color=vs.INK_2, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    vs.finalize(fig)
    path = args.out / "benchmark.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    print(f"  {path}")


if __name__ == "__main__":
    main()
