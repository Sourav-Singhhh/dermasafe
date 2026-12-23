"""Local CLI runner for DermaSafe Pass v2 engine (TECH-07).

Supports single text, single image, or batch CSV processing. Zero network calls.
"""

import argparse
import csv
import json
from pathlib import Path
import sys

# Ensure project root is importable when invoked as `python engine\run_cli.py`.
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from engine.dermocard import write_dermocard_html  # noqa: E402
from engine.matcher import DEFAULT_RULES_DIR, evaluate_text, load_rules  # noqa: E402
from engine.ocr_adapter import make_text_ocr_result, run_ocr_image  # noqa: E402

CSV_FIELDNAMES = [
    "case_id",
    "brand_label",
    "rulepack_version",
    "legal_verified_count",
    "read_quality",
    "inferred_class",
    "legally_established_class",
    "ingredient_status",
    "provenance_status",
    "ui_band",
    "latency_s",
    "all_findings_json",
]


def _result_to_row(case_id: str, result: dict) -> dict:
    return {
        "case_id": case_id,
        "brand_label": result["brand_label"],
        "rulepack_version": result["rulepack_version"],
        "legal_verified_count": result["legal_verified_count"],
        "read_quality": result["read_quality"],
        "inferred_class": result["inferred_class"],
        "legally_established_class": result["legally_established_class"],
        "ingredient_status": result["ingredient_status"],
        "provenance_status": result["provenance_status"],
        "ui_band": result["ui_band"],
        "latency_s": result["latency_s"],
        "all_findings_json": json.dumps(result["all_findings"], ensure_ascii=False),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DermaSafe Pass v2 local CLI runner")
    parser.add_argument("--text", type=str, default=None, help="Raw label/composition text")
    parser.add_argument("--image", type=str, default=None, help="Path to local image file")
    parser.add_argument("--batch-csv", type=str, default=None, help="Input CSV path for batch mode")
    parser.add_argument("--out", type=str, default=None, help="Output CSV path for batch mode")
    parser.add_argument(
        "--rules-dir",
        type=str,
        default=str(DEFAULT_RULES_DIR),
        help="Directory containing rule JSON files (default: engine/rules)",
    )
    parser.add_argument(
        "--dosage-form",
        type=str,
        default=None,
        help="Optional explicit dosage form (e.g. cream, gel)",
    )
    parser.add_argument(
        "--already-prescribed",
        action="store_true",
        help="Soften UI tone on RX_SCHEDULE_H only; never strips findings or overrides PROHIBITED_FDC",
    )
    parser.add_argument(
        "--dermocard-out",
        type=str,
        default=None,
        help="Optional output path for printable HTML DermoCard",
    )
    parser.add_argument(
        "--brand-label",
        type=str,
        default=None,
        help="Optional brand label strictly for pass-through logging (never affects rules)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    rules = load_rules(args.rules_dir)

    if args.batch_csv:
        if not args.out:
            parser.error("--out is required when using --batch-csv")
        in_path = Path(args.batch_csv)
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        rows_out: list[dict] = []

        with in_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for idx, row in enumerate(reader, start=1):
                case_id = (row.get("case_id") or f"row_{idx}").strip()
                input_text = row.get("input_text") or ""
                image_path = (row.get("image_path") or "").strip()
                dosage_form = (row.get("dosage_form") or args.dosage_form or "").strip() or None
                brand_label = (row.get("brand_label") or args.brand_label or "").strip() or None

                if image_path:
                    ocr = run_ocr_image(image_path)
                else:
                    ocr = make_text_ocr_result(input_text, read_quality="FULL_READ")

                result = evaluate_text(
                    ocr["raw_text"],
                    rules,
                    read_quality=ocr["read_quality"],
                    dosage_form=dosage_form,
                    already_prescribed=args.already_prescribed,
                    brand_label=brand_label,
                    ocr_latency_s=ocr["latency_s"],
                )
                rows_out.append(_result_to_row(case_id, result))

        with out_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()
            writer.writerows(rows_out)

        print(f"Processed {len(rows_out)} rows -> {out_path}")
        return 0

    if args.image:
        ocr = run_ocr_image(args.image)
    elif args.text is not None:
        ocr = make_text_ocr_result(args.text, read_quality="FULL_READ")
    else:
        parser.error("Provide one of --text, --image, or --batch-csv")
        return 2

    result = evaluate_text(
        ocr["raw_text"],
        rules,
        read_quality=ocr["read_quality"],
        dosage_form=args.dosage_form,
        already_prescribed=args.already_prescribed,
        brand_label=args.brand_label,
        ocr_latency_s=ocr["latency_s"],
    )

    if args.dermocard_out:
        out_html = write_dermocard_html(result, args.dermocard_out)
        print(f"DermoCard written -> {out_html}")

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
