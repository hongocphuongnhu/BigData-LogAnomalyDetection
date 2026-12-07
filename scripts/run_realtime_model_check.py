"""Chay mot bai kiem thu streaming bang verify_realtime.py va luu ket qua cho bao cao.

    python -B scripts/run_realtime_model_check.py --attack ddos
    python -B scripts/run_realtime_model_check.py --attack none

Ghi toan bo stdout/stderr ra data/logs/realtime_model_<attack>.log, tach khoi JSON ket qua cuoi cua
verify_realtime.py, dem them tu Elasticsearch (so cua so canh bao, so IP tan cong bi canh bao, bao nham
trong luc chay) roi luu data/reports/realtime_model_<attack>.json. Bai khong dat van duoc luu
(passed = false) chu khong chay lai de chon ket qua dep.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone

from stack_api import ROOT, request


def last_json_block(text: str) -> dict | None:
    """Khoi JSON cuoi: ddos/scan in nhieu dong (indent=2), none in mot dong."""
    lines = text.splitlines()
    for start in range(len(lines) - 1, -1, -1):
        if lines[start].startswith("{"):
            try:
                return json.loads("\n".join(lines[start:]))
            except json.JSONDecodeError:
                continue
    return None


def es_stats(manifest: dict, ended_at: str) -> dict:
    """Dem canh bao stream trong khoang [started_at, ended_at] cua lan chay nay."""
    window = {"range": {"detected_at": {"gte": manifest["started_at"], "lte": ended_at}}}
    base = [{"term": {"source": "stream"}}, window]
    attack_ips = manifest.get("attack_ips") or []
    body = {"size": 0, "query": {"bool": {"filter": base}}, "aggs": {
        "detector": {"terms": {"field": "detector", "size": 5}},
        "reason": {"terms": {"field": "reason", "size": 10}},
        "attack": {"filter": {"terms": {"ip": attack_ips or ["__none__"]}},
                   "aggs": {"ips": {"cardinality": {"field": "ip"}}}},
    }}
    res = request("POST", "/log-alerts/_search", body)
    total = res["hits"]["total"]["value"]
    attack = res["aggregations"]["attack"]
    features = request("POST", "/log-features/_count", {"query": {"bool": {"filter": base}}})["count"]
    return {
        "feature_windows": features,
        "alert_windows_total": total,
        "alert_windows_attack_ips": attack["doc_count"],
        "attack_ips": len(attack_ips),
        "attack_ips_alerted": attack["ips"]["value"],
        "false_positive_windows": total - attack["doc_count"],
        "detectors_seen": {b["key"]: b["doc_count"] for b in res["aggregations"]["detector"]["buckets"]},
        "reasons": {b["key"]: b["doc_count"] for b in res["aggregations"]["reason"]["buckets"]},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attack", choices=["none", "ddos", "scan", "brute_force", "sqli"], required=True)
    args = parser.parse_args()
    started = time.time()
    log_path = ROOT / "data" / "logs" / f"realtime_model_{args.attack}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run([sys.executable, "-B", "scripts/verify_realtime.py", "--attack", args.attack, "--detector", "model"],
                          cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    log_path.write_text(proc.stdout, encoding="utf-8")
    ended_at = datetime.now(timezone.utc).isoformat()

    # Thu muc chay moi nhat cua kieu tan cong nay, tao sau luc bat dau.
    runs = [p for p in (ROOT / "data" / "stream").glob(f"qa-{args.attack}-*") if p.stat().st_mtime >= started - 5]
    run_dir = max(runs, key=lambda p: p.stat().st_mtime) if runs else None
    manifest = json.loads((run_dir / "manifest.json").read_text()) if run_dir and (run_dir / "manifest.json").exists() else None

    report = {
        "run_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "detector": "kmeans_cblof",
        "attack": args.attack,
        "passed": proc.returncode == 0,
        "exit_code": proc.returncode,
        "run_id": run_dir.name if run_dir else None,
        "stdout_log": str(log_path.relative_to(ROOT)).replace("\\", "/"),
        "verify_result": last_json_block(proc.stdout) if proc.returncode == 0 else None,
        "error_tail": None if proc.returncode == 0 else proc.stdout.splitlines()[-15:],
    }
    if manifest:
        report["manifest"] = {k: manifest.get(k) for k in ("run_id", "started_at", "first_attack_at", "ended_at", "attack_ips",
                                                           "normal_records", "attack_records", "published_records")}
        report["es_counts"] = es_stats(manifest, ended_at)
    out = ROOT / "data" / "reports" / f"realtime_model_{args.attack}.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"attack": args.attack, "passed": report["passed"], "report": str(out.relative_to(ROOT))}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
