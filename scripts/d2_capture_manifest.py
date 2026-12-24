"""D2 held-out capture manifest builder & validator (no raw image commits).

Ensures ground-truth text, split (dev/test), device, lighting, and labeller IDs
are recorded before running OCR.
"""

import argparse
import csv
from pathlib import Path

REQUIRED_FIELDS = [
    "capture_id",
    "split",
    "device",
    "lighting",
    "labeller_id",
    "pack_panel",
    "ground_truth_text",
    "notes",
]

VALID_SPLITS = {"dev", "test"}


def init_manifest(out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=REQUIRED_FIELDS)
        writer.writeheader()
    print(f"Initialized empty D2 manifest -> {out_path}")


def validate_manifest(in_path: Path) -> int:
    with in_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        header = reader.fieldnames or []
        missing_cols = [c for c in REQUIRED_FIELDS if c not in header]
        if missing_cols:
            print(f"INVALID: missing columns {missing_cols}")
            return 1
        rows = list(reader)

    errors: list[str] = []
    seen_ids: set[str] = set()
    for idx, r in enumerate(rows, start=1):
        cid = (r.get("capture_id") or "").strip()
        split = (r.get("split") or "").strip().lower()
        labeller = (r.get("labeller_id") or "").strip()
        gt = (r.get("ground_truth_text") or "").strip()
        if not cid:
            errors.append(f"row {idx}: empty capture_id")
        elif cid in seen_ids:
            errors.append(f"row {idx}: duplicate capture_id {cid!r}")
        seen_ids.add(cid)
        if split not in VALID_SPLITS:
            errors.append(f"row {idx} ({cid}): invalid split {split!r}")
        if not labeller:
            errors.append(f"row {idx} ({cid}): missing labeller_id")
        if not gt:
            errors.append(f"row {idx} ({cid}): missing ground_truth_text")

    if errors:
        print(f"INVALID ({len(errors)} errors):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"VALID manifest: {len(rows)} rows (columns OK, no duplicates, all ground truth populated).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="D2 capture manifest helper (local-only)")
    parser.add_argument("--init", type=str, default=None, help="Create empty manifest CSV at path")
    parser.add_argument("--validate", type=str, default=None, help="Validate manifest CSV at path")
    args = parser.parse_args(argv)

    if args.init:
        init_manifest(Path(args.init))
        return 0
    if args.validate:
        return validate_manifest(Path(args.validate))
    parser.error("Provide --init <path> or --validate <path>")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
