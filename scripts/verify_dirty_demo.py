"""Doi chieu dap an chen loi (manifest cua simulator) voi bao cao dq cua ingest.

Chay tren host, chi can Python 3 stdlib:

    python scripts/verify_dirty_demo.py data/bronze/dirty_demo/_dirty_manifest.json \\
        data/reports/dq_sim_dirty_demo.json

In bang so sanh tung chi so, dong cuoi la DIRTY DEMO PASS hoac FAIL (exit 1),
ket qua ghi ra data/reports/dq_sim_dirty_demo_check.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO_ROOT / "data" / "reports" / "dq_sim_dirty_demo_check.json"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("manifest", help="File _dirty_manifest.json do simulator ghi.")
    p.add_argument("dq_report", help="File bao cao dq do ingest_http_access.py ghi.")
    p.add_argument("--out", default=str(DEFAULT_OUT), help="File JSON ket qua doi chieu.")
    args = p.parse_args(argv)

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    dq = json.loads(Path(args.dq_report).read_text(encoding="utf-8"))
    expected = manifest["expected"]

    checks = []
    for reason, want in expected["rejected_by_reason"].items():
        got = dq["rejected_by_reason"].get(reason, 0)
        checks.append({"metric": f"reject: {reason}", "expected": want, "detected": got})
    # Ly do ingest bao ma manifest khong co (vi du contract_violation cu) cung la sai.
    for reason, got in dq["rejected_by_reason"].items():
        if reason not in expected["rejected_by_reason"]:
            checks.append({"metric": f"reject: {reason}", "expected": 0, "detected": got})
    for key in ("duplicates_removed", "normalized_rows", "silver_rows"):
        checks.append({"metric": key, "expected": expected[key], "detected": dq[key]})
    checks.append({"metric": "rows_read", "expected": manifest["bronze_lines"], "detected": dq["rows_read"]})
    for key, got in dq["post_check"].items():
        checks.append({"metric": f"post_check: {key}", "expected": 0, "detected": got})
    for c in checks:
        c["ok"] = c["expected"] == c["detected"]

    passed = all(c["ok"] for c in checks)
    width = max(len(c["metric"]) for c in checks)
    print(f"{'Chi so':{width}s}  {'Dap an':>8s}  {'Phat hien':>9s}  Khop")
    for c in checks:
        print(f"{c['metric']:{width}s}  {c['expected']:>8d}  {c['detected']:>9d}  {'OK' if c['ok'] else 'SAI'}")
    print("DIRTY DEMO PASS" if passed else "DIRTY DEMO FAIL")

    result = {
        "manifest": args.manifest,
        "dq_report": args.dq_report,
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "injected": manifest["injected"],
        "checks": checks,
        "result": "PASS" if passed else "FAIL",
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Ket qua: {out}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
