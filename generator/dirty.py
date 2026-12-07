"""Chen dong log ban CO KIEM SOAT vao du lieu mo phong de kiem chung buoc lam sach.

Moi dong ban chi mang dung MOT loi va biet truoc ingest phai xu ly the nao,
nen manifest tra ve chinh la "dap an" de doi chieu voi bao cao dq cua
jobs/ingest_http_access.py (scripts/verify_dirty_demo.py).
"""
from __future__ import annotations

import copy
import json
import random
import uuid

from .log_contract import FIELD_ORDER, VALID_ANOMALY_LABELS

# Thu tu co dinh: gan loai loi theo vong tron tren danh sach da chon ngau
# nhien -> cac loai chia deu (lech nhau toi da 1 dong).
DIRTY_TYPES = (
    "malformed_json",
    "missing_required",
    "bad_timestamp",
    "invalid_enum",
    "out_of_range",
    "invariant_violation",
    "duplicate",
    "fixable_format",
)

# Loai bi ingest loai bo (ly do reject trung ten loai loi).
REJECT_TYPES = DIRTY_TYPES[:6]


def _new_trace_id(rng: random.Random) -> str:
    # trace_id moi cho dong ban: neu trung ban goc, buoc khu trung se an mat
    # dong ban truoc khi kiem tra contract va lam sai dap an.
    return str(uuid.UUID(int=rng.getrandbits(128)))


def _dumps(rec: dict) -> str:
    # Giu thu tu field nhu simulate.py; field bi xoa (missing_required) thi bo qua.
    return json.dumps({k: rec[k] for k in FIELD_ORDER if k in rec}, ensure_ascii=False)


def _make_dirty(kind: str, rec: dict, rng: random.Random) -> str:
    if kind == "duplicate":
        # Chep y nguyen (cung trace_id) -> ingest phai bo dung 1 ban.
        return _dumps(rec)

    d = copy.deepcopy(rec)
    d["trace_id"] = _new_trace_id(rng)

    if kind == "malformed_json":
        s = _dumps(d)
        # Cat giua chung: thieu dau "}" dong nen chac chan khong con la JSON hop le.
        return s[: rng.randint(len(s) // 4, 3 * len(s) // 4)]
    if kind == "missing_required":
        if rng.random() < 0.5:
            del d["ip"]
        else:
            d["status_code"] = None
    elif kind == "bad_timestamp":
        # "2026-01-10T00:00:01.123Z" -> "2026/01/10 00:00:01": van la chuoi (dung kieu)
        # nhung sai dinh dang ISO ma code dua vao de slice dt/hour.
        d["ts"] = d["ts"][:19].replace("-", "/").replace("T", " ")
    elif kind == "invalid_enum":
        if rng.random() < 0.5:
            d["method"] = "FETCH"
        else:
            d["cache_status"] = "UNKNOWN"
    elif kind == "out_of_range":
        field, value = rng.choice((("status_code", 999), ("latency_ms", -5), ("bytes_out", -1)))
        d[field] = value
    elif kind == "invariant_violation":
        if d["is_anomaly"]:
            d["anomaly_label"] = None
        else:
            d["anomaly_label"] = rng.choice(VALID_ANOMALY_LABELS)
    elif kind == "fixable_format":
        # Chi lech cach viet (khoang trang, hoa/thuong): ingest phai chuan hoa va GIU lai.
        field = rng.choice(("method", "cache_status", "event_type"))
        if field == "method":
            d["method"] = f" {d['method'].lower()} "
        elif field == "cache_status":
            d["cache_status"] = d["cache_status"].lower()
        else:
            d["event_type"] = d["event_type"].title()
    else:
        raise ValueError(f"Loai loi khong ho tro: {kind!r}")
    return _dumps(d)


def inject_dirty(
    records: list[dict], rate: float, rng: random.Random
) -> tuple[list[tuple[str, str]], dict]:
    """Tao them ~rate*len(records) dong ban, ban goc giu nguyen.

    Tra ve ([(hour_key, line)], manifest). hour_key = ts[:13] cua ban ghi goc
    ("YYYY-MM-DDTHH"), de ghi dong ban vao dung file theo gio.
    """
    n_dirty = min(len(records), round(rate * len(records)))
    picked = rng.sample(range(len(records)), n_dirty)

    lines: list[tuple[str, str]] = []
    injected = {k: 0 for k in DIRTY_TYPES}
    for i, idx in enumerate(picked):
        kind = DIRTY_TYPES[i % len(DIRTY_TYPES)]
        rec = records[idx]
        lines.append((rec["ts"][:13], _make_dirty(kind, rec, rng)))
        injected[kind] += 1

    manifest = {
        "dirty_rate": rate,
        "clean_records": len(records),
        "dirty_lines": n_dirty,
        "bronze_lines": len(records) + n_dirty,
        "injected": injected,
        "expected": {
            "rejected_by_reason": {k: injected[k] for k in REJECT_TYPES},
            "duplicates_removed": injected["duplicate"],
            "normalized_rows": injected["fixable_format"],
            "silver_rows": len(records) + injected["fixable_format"],
        },
    }
    return lines, manifest
