"""D1 text-trap harness: runs composition strings/traps against local engine rules.

Reports mechanical status counts and metadata only — does NOT claim legal verification.
"""

import argparse
from collections import Counter
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.matcher import evaluate_text, load_rules  # noqa: E402

DEFAULT_INPUT = ROOT / "tests" / "adversarial" / "adversarial_strings.csv"
DEFAULT_RULES = ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="D1 text-trap harness (local-only)")
    parser.add_argument("--input-csv", type=str, default=str(DEFAULT_INPUT))
    parser.add_argument("--rules-dir", type=str, default=str(DEFAULT_RULES))
    parser.add_argument("--out-csv", type=str, default=None)
    args = parser.parse_args(argv)

    rules = load_rules(args.rules_dir, production_mode=False)
    in_path = Path(args.input_csv)
    with in_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    status_counts: Counter[str] = Counter()
    band_counts: Counter[str] = Counter()
    out_rows: list[dict] = []

    for row in rows:
        cid = row.get("case_id", "")
        stratum = row.get("stratum", "")
        text = row.get("input_text", "")
        res = evaluate_text(text, rules, read_quality="FULL_READ")
        status_counts[res["ingredient_status"]] += 1
        band_counts[res["ui_band"]] += 1
        out_rows.append(
            {
                "case_id": cid,
                "stratum": stratum,
                "rulepack_version": res["rulepack_version"],
                "legal_verified_count": res["legal_verified_count"],
                "ingredient_status": res["ingredient_status"],
                "inferred_class": res["inferred_class"],
                "ui_band": res["ui_band"],
                "latency_s": res["latency_s"],
            }
        )

    if args.out_csv:
        out_p = Path(args.out_csv)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with out_p.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()) if out_rows else [])
            if out_rows:
                writer.writeheader()
                writer.writerows(out_rows)

    print(f"D1 Harness Summary (NON-LEGAL MECHANICAL CHECK)")
    print(f"  Input rows: {len(rows)}")
    print(f"  Rulepack:   {rules['rulepack_version']} (verified={rules['legal_verified_count']}, draft={rules['draft_entry_count']})")
    print(f"  Statuses:   {dict(sorted(status_counts.items()))}")
    print(f"  UI bands:   {dict(sorted(band_counts.items()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
