"""Ve hinh thong ke loi tu cac CSV nho do jobs/error_analytics.py ghi ra.

Chay tren HOST, sau khi da chay job (khong doc silver, chi doc CSV vai tram dong):

    python analysis/error_stats_figures.py

Hinh ghi vao data/reports/figures/errors_*.png (style chung: analysis/vizstyle.py).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter

import vizstyle as vs

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSV_DIR = REPO_ROOT / "data" / "reports" / "error_stats"
DEFAULT_OUT = REPO_ROOT / "data" / "reports" / "figures"

STATUS_CLASSES = ["2xx", "3xx", "4xx", "5xx"]
SOURCE_NAMES = {"nasa": "NASA 07/1995", "sim": "Mô phỏng"}
SOURCE_COLORS = {"nasa": vs.SERIES[0], "sim": vs.SERIES[1]}
LABEL_ORDER = ["normal", "brute_force", "sqli", "scan", "ddos"]


def fig_hourly_nasa(hourly: pd.DataFrame, out: Path) -> None:
    nasa = hourly[hourly["source"] == "nasa"].copy()
    nasa["hour_ts"] = pd.to_datetime(nasa["hour_ts"])
    nasa = nasa.set_index("hour_ts").sort_index()
    # Reindex day du tung gio: gio khong co request (server sap 01-03/08) thanh khoang trong, khong noi lien.
    full = nasa.asfreq("h")
    spikes = nasa[nasa["is_spike"]]
    mean_rate = nasa["error_rate"].mean()

    fig, ax = plt.subplots(figsize=(12, 4.6))
    ax.plot(full.index, full["error_rate"] * 100, color=vs.SERIES[0], linewidth=1.1, label="Tỷ lệ lỗi mỗi giờ")
    ax.axhline(mean_rate * 100, color=vs.MUTED, linewidth=1, label=f"Trung bình {vs.pct(mean_rate, 2)}")
    ax.scatter(spikes.index, spikes["error_rate"] * 100, color=vs.SERIES[1], s=36, zorder=3,
               label="Giờ đột biến, z từ 3 và từ 50 request")
    top3 = spikes.sort_values("z_score", ascending=False).head(3).sort_index()
    for i, (ts, row) in enumerate(top3.iterrows()):
        # Hai gio dot bien sat nhau (23/07, 24/07): nhan truoc dat ben trai de khong de len nhau.
        left = i < len(top3) - 1 and (top3.index[i + 1] - ts) < pd.Timedelta(days=3)
        ax.annotate(f"{ts:%d/%m}, {ts.hour} giờ\n{vs.pct(row['error_rate'], 1)}, z = {vs.vn(row['z_score'], 1)}",
                    (ts, row["error_rate"] * 100), xytext=(-8 if left else 8, 4), textcoords="offset points",
                    ha="right" if left else "left", fontsize=8, color=vs.INK_2)
    ax.yaxis.set_major_formatter(vs.vn_formatter(1, " %"))
    ax.set_xlabel("Thời gian theo giờ UTC")
    ax.set_ylabel("Tỷ lệ lỗi 4xx và 5xx, %")
    ax.set_title("NASA 07/1995, tỷ lệ lỗi theo giờ và giờ lỗi tăng đột biến", pad=18)
    vs.subtitle(ax, f"{len(nasa)} giờ có request, {len(spikes)} giờ đột biến, z score tính trong cùng nguồn bằng Spark SQL")
    ax.legend(loc="upper left")
    vs.save(fig, out, "errors_hourly_nasa.png")


def fig_status_by_source(summary: pd.DataFrame, out: Path) -> None:
    summary = summary.set_index("source")
    share = summary[[f"status_{c}" for c in STATUS_CLASSES]].div(summary["requests"], axis=0) * 100
    share.columns = STATUS_CLASSES

    fig, ax = plt.subplots(figsize=(9, 4.6))
    width = 0.38
    xs = range(len(STATUS_CLASSES))
    for i, src in enumerate(share.index):
        pos = [x + (i - 0.5) * width for x in xs]
        bars = ax.bar(pos, share.loc[src], width, label=f"{SOURCE_NAMES.get(src, src)}, {vs.vn(summary.loc[src, 'requests'])} request",
                      **vs.bar_kwargs(SOURCE_COLORS.get(src, vs.SERIES[i])))
        for bar, v in zip(bars, share.loc[src]):
            ax.annotate(f"{vs.vn(v, 2)} %" if v >= 0.1 else f"{vs.vn(v, 3)} %", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, color=vs.INK_2)
    ax.set_xticks(list(xs), STATUS_CLASSES)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",") + " %"))
    ax.set_xlabel("Nhóm mã trạng thái HTTP")
    ax.set_ylabel("Tỷ lệ request, %, thang log")
    ax.set_title("Phân bố nhóm mã trạng thái theo nguồn log", pad=18)
    rates = ", ".join(f"{SOURCE_NAMES.get(s, s)} {vs.pct(summary.loc[s, 'error_rate'], 2)}" for s in summary.index)
    vs.subtitle(ax, f"Tỷ lệ lỗi 4xx và 5xx, {rates}")
    ax.legend(loc="upper right")
    vs.save(fig, out, "errors_status_by_source.png")


def fig_by_label_sim(by_label: pd.DataFrame, out: Path) -> None:
    by_label = by_label.set_index("label").reindex([l for l in LABEL_ORDER if l in set(by_label["label"])])
    metrics = [("rate_4xx", "Tỷ lệ 4xx"), ("rate_401", "Tỷ lệ 401"),
               ("rate_5xx", "Tỷ lệ 5xx"), ("cache_miss_rate", "Tỷ lệ cache MISS")]
    colors = [vs.ATTACK_COLORS.get(l, vs.NEUTRAL) for l in by_label.index]

    fig, axes = plt.subplots(1, len(metrics), figsize=(12, 4.2), sharey=True)
    ys = range(len(by_label))
    for ax, (col, title) in zip(axes, metrics):
        vals = by_label[col] * 100
        ax.barh(list(ys), vals, height=0.6, **{**vs.bar_kwargs(vs.NEUTRAL), "color": colors})
        for y, v in zip(ys, vals):
            ax.annotate(f"{vs.vn(v, 1)} %", (v, y), xytext=(3, 0), textcoords="offset points",
                        va="center", fontsize=8, color=vs.INK_2)
        ax.set_xlim(0, 125)
        ax.set_xticks([0, 50, 100])
        ax.xaxis.set_major_formatter(vs.vn_formatter(0, " %"))
        ax.set_xlabel(f"{title}, % request")
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(list(ys), [f"{l}, {vs.vn(by_label.loc[l, 'requests'])}" for l in by_label.index])
    axes[0].invert_yaxis()
    fig.suptitle("Log mô phỏng, tỷ lệ lỗi theo kiểu tấn công", x=0.01, ha="left",
                 fontsize=12, fontweight="semibold", color=vs.INK)
    fig.text(0.01, 0.9, "Theo nhãn anomaly_label, normal là không tấn công, số sau tên nhãn là số request",
             color=vs.INK_2, fontsize=9)
    # Khong dung vs.save: tieu de dai dat tren axes[0] lam tight_layout noi rong khe giua cac panel.
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    vs.finalize(fig)
    path = out / "errors_by_label_sim.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    print(f"  {path}")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv-dir", type=Path, default=DEFAULT_CSV_DIR)
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = p.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    vs.apply()

    hourly = pd.read_csv(args.csv_dir / "hourly_errors.csv")
    hourly["is_spike"] = hourly["is_spike"].astype(str).str.lower() == "true"
    print("Ghi hinh:")
    fig_hourly_nasa(hourly, args.out)
    fig_status_by_source(pd.read_csv(args.csv_dir / "status_summary.csv"), args.out)
    fig_by_label_sim(pd.read_csv(args.csv_dir / "by_label.csv"), args.out)


if __name__ == "__main__":
    main()
