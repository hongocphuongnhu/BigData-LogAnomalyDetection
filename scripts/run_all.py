"""Dieu phoi serving cua Nhu; chi export artifact that da co tren may."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from stack_api import ROOT

HDFS = "hdfs://namenode:9000/lake"
HDFS_CMD = ("docker", "compose", "exec", "-T", "namenode", "hdfs", "dfs")
PIPELINE_REPORT = ROOT / "data/reports/hdfs_pipeline.json"
# So lieu chinh thuc trong plan 261205; lech la hoi quy, phai dung truoc khi export ES.
EXPECTED_ROWS = {"raw_nasa": 1_891_715, "silver_nasa": 1_891_709, "rejected_nasa": 6,
                 "silver_sim": 1_065_283, "features_sim": 238_295, "features_nasa": 358_687}
LOG_PREFIX = ""
STEPS: list[dict] = []


def run(*command: str) -> None:
    print("RUN: " + " ".join(command), flush=True)
    if "hdfs" in command:
        result = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if result.returncode:
            print(result.stdout[-6000:])
            raise subprocess.CalledProcessError(result.returncode, command)
    else:
        subprocess.run(command, cwd=ROOT, check=True)


def submit(job: str, *args: str, step: dict | None = None) -> None:
    command = ("docker", "compose", "exec", "-T", "spark-master", "/opt/spark/bin/spark-submit", "--master", "spark://spark-master:7077",
        "--conf", "spark.sql.shuffle.partitions=16", "--conf", "spark.hadoop.dfs.replication=1",
        "--py-files", "/opt/spark/jobs/features_common.py", f"/opt/spark/jobs/{job}", *args)
    logs = ROOT / "data/logs"
    logs.mkdir(parents=True, exist_ok=True)
    suffix = "-".join(args[args.index(flag) + 1] for flag in ("--what", "--source") if flag in args) or "demo"
    name = LOG_PREFIX + job.removesuffix(".py") + "-" + suffix
    path = logs / (name + ".log")
    print("RUN: " + " ".join(command) + f" (log: {path.relative_to(ROOT)})", flush=True)
    started = time.monotonic()
    with path.open("w", encoding="utf-8") as output:
        result = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT)
    seconds = round(time.monotonic() - started, 1)
    if result.returncode:
        print("\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-40:]))
        raise subprocess.CalledProcessError(result.returncode, command)
    if step is not None:
        STEPS.append({**step, "job": " ".join((job, *args[args.index("--source"):args.index("--source") + 2]))
                      if "--source" in args else job, "seconds": seconds, "log": str(path.relative_to(ROOT))})
    print(f"OK: {job} ({seconds}s)", flush=True)


def upload_hdfs(local: str, target: str) -> None:
    # Parquet ghi lai doi ten part-file. Ghep folder cu se nhan doi du lieu.
    # Dua vao staging, doi folder; giu ban cu trong _history de co the khoi phuc.
    command = ("docker", "compose", "exec", "-T", "namenode", "hdfs", "dfs")
    identity = uuid.uuid4().hex
    staging, history = f"/lake/_staging/{identity}", f"/lake/_history/{identity}"
    name = Path(local).name
    destination = f"/lake/{target}/{name}"
    run(*command, "-mkdir", "-p", staging, history, f"/lake/{target}")
    run(*command, "-put", f"/data/{local}", staging + "/")
    exists = subprocess.run((*command, "-test", "-e", destination), cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if exists:
        run(*command, "-mv", destination, history + "/")
    try:
        run(*command, "-mv", f"{staging}/{name}", destination)
    except subprocess.CalledProcessError:
        if exists:
            run(*command, "-mv", f"{history}/{name}", destination)
        raise


def prepare_batch() -> None:
    # Dung nguyen job cua Dinh; model SIM da chot chi load, khong train/ghi de.
    ensure_batch_inputs()
    submit("ingest_nasa.py", "--dq-report", "/opt/spark/data/raw/setup/demo_dq_nasa.json")
    submit("ingest_http_access.py", "--bronze-path", "/opt/spark/data/bronze/demo_sim", "--silver-path", "/opt/spark/data/silver/demo_sim")
    # Dynamic partition overwrite khong bao dam co _SUCCESS tai root.
    (ROOT / "data/silver/demo_sim/_DEMO_READY").touch()
    for source in ("nasa", "sim"):
        extra = ("--silver-path", "/opt/spark/data/silver/demo_sim") if source == "sim" else ()
        submit("build_features.py", *extra, "--source", source)
        submit("score_demo_batch.py", "--source", source)


def hdfs_exists(path: str) -> bool:
    return subprocess.run((*HDFS_CMD, "-test", "-e", path), cwd=ROOT, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL).returncode == 0


def hdfs_output(*args: str) -> str:
    result = subprocess.run((*HDFS_CMD, *args), cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if result.returncode:
        print(result.stderr[-3000:])
        raise subprocess.CalledProcessError(result.returncode, args)
    return result.stdout


def archive_hdfs(paths: list[str]) -> None:
    # Output cu (thuong la ban -put tu local) chuyen vao _history thay vi xoa,
    # de chac chan output moi do chinh Spark ghi ma van khoi phuc duoc.
    history = f"/lake/_history/{uuid.uuid4().hex}"
    moved = False
    for path in paths:
        if hdfs_exists(path):
            target = history + "/" + path.removeprefix("/lake/").replace("/", "__")
            if not moved:
                run(*HDFS_CMD, "-mkdir", "-p", history)
                moved = True
            run(*HDFS_CMD, "-mv", path, target)


def timed_upload(local: str, target: str) -> None:
    started = time.monotonic()
    upload_hdfs(local, target)
    STEPS.append({"job": "hdfs dfs -put", "input": f"/opt/spark/data/{local}",
                  "output": f"{HDFS}/{target}/{Path(local).name}", "seconds": round(time.monotonic() - started, 1)})


def ensure_batch_inputs() -> None:
    if sys.platform == "win32":
        run("powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "scripts/download_nasa.ps1")
    else:
        run("sh", "scripts/download_nasa.sh")
    bronze = ROOT / "data/bronze/demo_sim"
    marker = bronze / "_SUCCESS"
    if not marker.exists():
        if list(bronze.rglob("*.jsonl")):
            raise RuntimeError("Bronze demo_sim chua hoan tat. Kiem tra du lieu truoc khi sinh lai de tranh trung.")
        run(sys.executable, "-B", "-m", "generator.simulate", "--minutes", "1440", "--rate", "12",
            "--attack-repeat", "30", "--start", "2026-01-10T00:00:00Z", "--seed", "42", "--out-dir", str(bronze))
        marker.touch()


def prepare_batch_hdfs() -> None:
    """Moi buoc batch doc va ghi hdfs://; chi raw/bronze dua vao ho bang -put."""
    ensure_batch_inputs()
    run(*HDFS_CMD, "-mkdir", "-p", "/lake/raw", "/lake/bronze", "/lake/silver/_rejected", "/lake/gold/models")
    timed_upload("raw/nasa", "raw")
    timed_upload("bronze/demo_sim", "bronze")
    archive_hdfs(["/lake/silver/nasa_access", "/lake/silver/_rejected/nasa_access", "/lake/silver/demo_sim",
                  "/lake/silver/_rejected/demo_sim",
                  *(f"/lake/gold/{kind}_{source}" for kind in ("features", "scores", "alerts") for source in ("nasa", "sim"))])
    reports = "/opt/spark/data/reports"
    submit("ingest_nasa.py", "--raw-path", f"{HDFS}/raw/nasa", "--silver-path", f"{HDFS}/silver/nasa_access",
           "--rejected-path", f"{HDFS}/silver/_rejected/nasa_access", "--dq-report", f"{reports}/dq_nasa.json",
           step={"input": f"{HDFS}/raw/nasa", "output": f"{HDFS}/silver/nasa_access"})
    submit("ingest_http_access.py", "--bronze-path", f"{HDFS}/bronze/demo_sim", "--silver-path", f"{HDFS}/silver/demo_sim",
           "--rejected-path", f"{HDFS}/silver/_rejected/demo_sim", "--dq-report", f"{reports}/dq_sim.json",
           step={"input": f"{HDFS}/bronze/demo_sim", "output": f"{HDFS}/silver/demo_sim"})
    for source, silver in (("nasa", "nasa_access"), ("sim", "demo_sim")):
        features = f"{HDFS}/gold/features_{source}"
        submit("build_features.py", "--source", source, "--silver-path", f"{HDFS}/silver/{silver}", "--gold-path", features,
               step={"input": f"{HDFS}/silver/{silver}", "output": features})
        submit("score_demo_batch.py", "--source", source, "--features-path", features, "--gold-root", f"{HDFS}/gold",
               step={"input": features, "output": f"{HDFS}/gold/scores_{source}, {HDFS}/gold/alerts_{source}"})
    # Chi luu tru: streaming van load model dong bang o local.
    timed_upload("gold/models/kmeans_core", "gold/models")
    write_lake_evidence()


def write_lake_evidence() -> None:
    counts_local = ROOT / "data/logs/verify_lake.json"
    text = {"raw_nasa": "raw/nasa", "bronze_sim": "bronze/demo_sim"}
    parquet = {"silver_nasa": "silver/nasa_access", "rejected_nasa": "silver/_rejected/nasa_access",
               "silver_sim": "silver/demo_sim", "rejected_sim": "silver/_rejected/demo_sim",
               **{f"{kind}_{source}": f"gold/{kind}_{source}" for source in ("nasa", "sim") for kind in ("features", "scores", "alerts")}}
    args = [*(a for name, rel in text.items() for a in ("--text", f"{name}={HDFS}/{rel}")),
            *(a for name, rel in parquet.items() for a in ("--parquet", f"{name}={HDFS}/{rel}"))]
    submit("verify_lake.py", "--out", "/opt/spark/data/logs/verify_lake.json", *args)
    counts = json.loads(counts_local.read_text(encoding="utf-8"))
    sizes = {}
    for layer in ("raw", "bronze", "silver", "gold"):
        size = hdfs_output("-du", "-s", f"/lake/{layer}").split()
        sizes[layer] = {"bytes": int(size[0]), "bytes_with_replication": int(size[1])}
    reports = ROOT / "data/reports"
    usage = hdfs_output("-du", "-h", "/lake/raw", "/lake/bronze", "/lake/silver", "/lake/gold")
    (reports / "hdfs_usage.txt").write_text(usage, encoding="utf-8")
    fsck = subprocess.run(("docker", "compose", "exec", "-T", "namenode", "hdfs", "fsck", "/lake"), cwd=ROOT,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
    # Chi giu phan tom tat; phan dau liet ke tung file rat dai.
    summary = fsck[fsck.find("Status:"):] if "Status:" in fsck else fsck
    (reports / "hdfs_fsck.txt").write_text(summary, encoding="utf-8")
    mismatches = {name: {"expected": want, "actual": counts.get(name, {}).get("rows")}
                  for name, want in EXPECTED_ROWS.items() if counts.get(name, {}).get("rows") != want}
    report = {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "lake": HDFS,
              "steps": STEPS, "rows": counts, "hdfs_du": sizes, "expected_rows": EXPECTED_ROWS,
              "matches_official": not mismatches, "mismatches": mismatches}
    PIPELINE_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, entry in counts.items():
        print(f"ROWS {name}: {entry['rows']}", flush=True)
    if mismatches:
        raise RuntimeError("So dong lech so lieu chinh thuc, KHONG export: " + json.dumps(mismatches))
    print("BATCH HDFS OK: so dong khop so lieu chinh thuc", flush=True)


def serve_hdfs() -> None:
    """Export ES tu HDFS; khong -put silver local de khong de len silver vua sinh tren HDFS."""
    sources = {"logs-sim": "silver/demo_sim", "logs-nasa": "silver/nasa_access",
               **{f"{kind}:{source}": f"gold/{folder}_{source}" for source in ("sim", "nasa")
                  for kind, folder in (("features", "scores"), ("alerts", "alerts"))}}
    missing = [rel for rel in sources.values() if not hdfs_exists(f"/lake/{rel}")]
    if missing:
        raise FileNotFoundError("Thieu tren HDFS: " + ", ".join(missing))
    run(sys.executable, "-B", "scripts/es_setup.py")
    serve_steps = []
    for what, rel in sources.items():
        kind, _, source = what.partition(":")
        extra = ("--source", source) if source else ()
        started = time.monotonic()
        submit("export_to_es.py", "--what", kind, *extra, "--replace-source", "--input-path", f"{HDFS}/{rel}")
        serve_steps.append({"job": f"export_to_es.py --what {kind}" + (f" --source {source}" if source else ""),
                            "input": f"{HDFS}/{rel}", "output": "elasticsearch", "seconds": round(time.monotonic() - started, 1)})
    run(sys.executable, "-B", "scripts/kibana_setup.py")
    if PIPELINE_REPORT.exists():
        report = json.loads(PIPELINE_REPORT.read_text(encoding="utf-8"))
        report["serve_steps"] = serve_steps
        PIPELINE_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SERVING HDFS OK", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--batch", action="store_true", help="Can job Phase 02-04 cua Dinh da duoc ban giao")
    parser.add_argument("--bootstrap", action="store_true", help="Build/up Docker stack truoc khi chay")
    parser.add_argument("--hdfs", action="store_true", help="Dua them NASA va gold batch len HDFS")
    parser.add_argument("--lake", choices=["local", "hdfs"], default="local",
                        help="hdfs: moi job batch doc/ghi hdfs://namenode:9000/lake, export ES tu HDFS")
    args = parser.parse_args()
    if args.bootstrap:
        run("docker", "compose", "up", "-d", "--build")
    if args.lake == "hdfs":
        global LOG_PREFIX
        LOG_PREFIX = "hdfs-"
        if args.batch:
            prepare_batch_hdfs()
        if args.serve:
            serve_hdfs()
        return
    if args.batch:
        prepare_batch()
        if not args.serve:
            return
    full_sim = (ROOT / "data/silver/demo_sim/_DEMO_READY").exists()
    silver_sim = "demo_sim" if full_sim else "http_access"
    if not full_sim and not list((ROOT / "data" / "bronze" / "http_access").rglob("*.jsonl")):
        run(sys.executable, "-B", "-m", "generator.simulate", "--minutes", "30", "--rate", "2", "--seed", "42")
    # Upload boi Docker truc tiep de Linux va Windows dung chung orchestration.
    run("docker", "compose", "exec", "-T", "namenode", "hdfs", "dfs", "-mkdir", "-p", "/lake/bronze", "/lake/raw/nasa", "/lake/silver", "/lake/gold")
    bronze_sim = "demo_sim" if full_sim else "http_access"
    upload_hdfs(f"bronze/{bronze_sim}", "bronze")
    if full_sim:
        upload_hdfs("silver/demo_sim", "silver")
    else:
        submit("ingest_http_access.py", "--bronze-path", "hdfs://namenode:9000/lake/bronze/http_access",
               "--silver-path", "hdfs://namenode:9000/lake/silver/http_access", "--rejected-path", "hdfs://namenode:9000/lake/silver/_rejected/http_access")
    if args.hdfs:
        for local, target in (("raw/nasa", "raw"), ("silver/nasa_access", "silver"),
                              *((f"gold/{kind}_{source}", "gold") for source in ("sim", "nasa") for kind in ("features", "scores", "alerts"))):
            if not (ROOT / "data" / local).is_dir():
                raise FileNotFoundError(local)
            upload_hdfs(local, target)
    run(sys.executable, "-B", "scripts/es_setup.py")
    submit("export_to_es.py", "--what", "logs-sim", "--replace-source", "--input-path", f"hdfs://namenode:9000/lake/silver/{silver_sim}")
    skipped = []
    for source, silver_name in (("sim", "http_access"), ("nasa", "nasa_access")):
        if source == "nasa":
            path = ROOT / "data" / "silver" / silver_name
            if list(path.rglob("*.parquet")):
                submit("export_to_es.py", "--what", "logs-nasa", "--replace-source", "--input-path", "/opt/spark/data/silver/nasa_access")
            else:
                skipped.append("silver NASA")
        for kind, directory in (("features", "scores"), ("alerts", "alerts")):
            path = ROOT / "data" / "gold" / f"{directory}_{source}"
            if list(path.rglob("*.parquet")):
                submit("export_to_es.py", "--what", kind, "--source", source, "--replace-source", "--input-path", f"/opt/spark/data/gold/{directory}_{source}")
            else:
                skipped.append(f"{directory}_{source}")
    run(sys.executable, "-B", "scripts/kibana_setup.py")
    if args.batch and skipped:
        raise RuntimeError("Demo batch chua du artifact: " + ", ".join(skipped))
    print("SERVING OK. Artifact chua ban giao: " + (", ".join(skipped) or "khong co"))
    print("Streaming chay rieng: scripts/submit.ps1 stream_detect.py; python -m generator.stream_simulate --attack ddos")


if __name__ == "__main__":
    main()
