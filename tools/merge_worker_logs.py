"""Merge parallel worker logs (one API key/project each) into the main run log.

Workers started with ``experiment.py run --seen MAIN --claims-dir DIR --key-env VAR``
write to their own ``--out`` files. Run this only after every worker has stopped:
worker rows are appended to MAIN in UTC order (idempotent: rows already present are
skipped), so the analysis rule "latest row per trial_key" keeps the latest attempt.
Claims with no logged row (a worker killed mid-call) are reported and can be removed
with --release-orphans so the trial is run again.

Usage:
  python tools/merge_worker_logs.py --main runs/live_holdout_gemini31fl.jsonl \
      --workers runs/workers/*.jsonl --claims-dir runs/workers/claims [--release-orphans]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dataset import json_line, read_jsonl  # noqa: E402
from experiment import MEASURED  # noqa: E402


def row_id(row: dict) -> tuple[str, int, str]:
    return (row["trial_key"], int(row.get("attempt", 1)), row["utc"])


def merge(main: Path, workers: list[Path], claims_dir: Path | None = None,
          release_orphans: bool = False) -> dict:
    main_rows = read_jsonl(main) if main.exists() else []
    present = {row_id(r) for r in main_rows}
    # A trial already measured in MAIN is never replaced: if a process without claims
    # wrote to MAIN while workers ran, the MAIN row counts and the worker duplicate is
    # dropped (a fixed rule that does not depend on either outcome).
    main_latest: dict[str, dict] = {}
    for r in main_rows:
        main_latest[r["trial_key"]] = r
    measured_in_main = {k for k, r in main_latest.items()
                        if r.get("response", {}).get("status") in MEASURED}
    new_rows: list[dict] = []
    dropped: list[str] = []
    for w in workers:
        if w.resolve() == main.resolve() or not w.exists():
            continue
        for r in read_jsonl(w):
            if row_id(r) in present:
                continue
            if r["trial_key"] in measured_in_main:
                dropped.append(r["trial_key"])
                continue
            present.add(row_id(r))
            new_rows.append(r)
    new_rows.sort(key=lambda r: (r["utc"], int(r.get("attempt", 1))))

    # Keep "latest row wins" equal to "highest attempt wins".
    best_attempt: dict[str, int] = {}
    for r in main_rows:
        best_attempt[r["trial_key"]] = max(best_attempt.get(r["trial_key"], 0), int(r.get("attempt", 1)))
    stale = [r["trial_key"] for r in new_rows if int(r.get("attempt", 1)) < best_attempt.get(r["trial_key"], 0)]
    if stale:
        raise ValueError(f"{len(stale)} worker rows are older attempts than rows already in {main}: {stale[:3]}")

    with main.open("a", encoding="utf-8", newline="\n") as fh:
        for r in new_rows:
            fh.write(json_line(r) + "\n")

    latest: dict[str, dict] = {}
    for r in read_jsonl(main):
        latest[r["trial_key"]] = r
    status: dict[str, int] = {}
    for r in latest.values():
        s = r.get("response", {}).get("status")
        status[s] = status.get(s, 0) + 1

    orphans: list[str] = []
    if claims_dir is not None and claims_dir.exists():
        logged = {(r["trial_key"], int(r.get("attempt", 1))) for r in read_jsonl(main)}
        for c in sorted(claims_dir.glob("*.claim")):
            info = json.loads(c.read_text(encoding="utf-8"))
            if (info["trial_key"], int(info["attempt"])) not in logged:
                orphans.append(info["trial_key"])
                if release_orphans:
                    c.unlink()

    return {
        "appended": len(new_rows),
        "dropped_duplicates_measured_in_main": len(dropped),
        "unique_trials": len(latest),
        "latest_status": status,
        "orphan_claims": len(orphans),
        "orphans_released": release_orphans and bool(orphans),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--main", type=Path, required=True)
    ap.add_argument("--workers", type=Path, nargs="+", required=True)
    ap.add_argument("--claims-dir", type=Path, default=None)
    ap.add_argument("--release-orphans", action="store_true")
    args = ap.parse_args(argv)
    print(json.dumps(merge(args.main, args.workers, args.claims_dir, args.release_orphans), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
