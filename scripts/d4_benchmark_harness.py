"""D4 benchmark harness: summarizes engine vs. DesiUtils steroid checker & multi-run LLM CSVs.

Zero fabricated data — handles empty template CSVs cleanly.
"""

import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DESI_CSV = ROOT / "results" / "desiutils_steroid_pilot_template.csv"


def summarize_desiutils(csv_path: Path) -> dict:
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        return {"rows": 0, "agreement": {}}
    agreement_counts = Counter((r.get("agreement") or "UNFILLED").strip() for r in rows)
    return {"rows": len(rows), "agreement": dict(sorted(agreement_counts.items()))}


def summarize_llm_runs(csv_path: Path) -> dict:
    """Expects columns: case_id, run_id, verdict."""
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        return {"rows": 0, "cases": 0, "contradictions": 0}
    by_case: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        cid = (r.get("case_id") or "").strip()
        verdict = (r.get("verdict") or "").strip()
        if cid:
            by_case[cid].add(verdict)
    contradictions = sum(1 for vset in by_case.values() if len(vset) > 1)
    return {"rows": len(rows), "cases": len(by_case), "contradictions": contradictions}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="D4 benchmark summary harness (local-only)")
    parser.add_argument("--desiutils-csv", type=str, default=str(DEFAULT_DESI_CSV))
    parser.add_argument("--llm-runs-csv", type=str, default=None)
    args = parser.parse_args(argv)

    desi_summary = summarize_desiutils(Path(args.desiutils_csv))
    print("=== D4 Benchmark Harness Summary ===")
    print(f"DesiUtils CSV ({args.desiutils_csv}): {desi_summary}")
    if args.llm_runs_csv:
        llm_summary = summarize_llm_runs(Path(args.llm_runs_csv))
        print(f"LLM runs CSV ({args.llm_runs_csv}): {llm_summary}")
    else:
        print("LLM runs CSV: (not provided)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
