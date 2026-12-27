"""D2 held-out physical-pack OCR + engine evaluation runner.

Processes every image referenced in `results/d2_capture_manifest_template.csv` through
`engine.ocr_adapter.run_ocr_image()` and `engine.matcher.evaluate_text()` using the
UNVERIFIED smoke rulepack (`0.1.0-UNVERIFIED-SMOKE` draft mode).

Writes row-level metrics only (no raw images) to `results/d2_capture_eval_results.csv`
and a concise summary to `results/d2_capture_eval_summary.md`.
"""

from collections import Counter
import csv
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.matcher import evaluate_text, load_rules  # noqa: E402
from engine.ocr_adapter import run_ocr_image  # noqa: E402

MANIFEST_CSV = ROOT / "results" / "d2_capture_manifest_template.csv"
IMG_DIR = ROOT / "dataset_a_physical"
SMOKE_RULES_DIR = ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED"
OUT_CSV = ROOT / "results" / "d2_capture_eval_results.csv"
OUT_MD = ROOT / "results" / "d2_capture_eval_summary.md"


def _extract_filename(notes: str) -> str:
    m = re.search(r"file=([^;]+)", notes or "")
    return m.group(1).strip() if m else ""


def _ground_truth_verdict(gt_text: str) -> str:
    low = (gt_text or "").lower()
    if "unreadable_image" in low:
        return "UNREADABLE_IMAGE"
    if "clean_cosmetic" in low or "no steroid/hq/tretinoin visible" in low:
        return "NONE_DETECTED"
    return "REVIEW_REQUIRED"


def main() -> int:
    rules = load_rules(SMOKE_RULES_DIR, production_mode=False)
    with MANIFEST_CSV.open("r", encoding="utf-8", newline="") as fh:
        manifest_rows = list(csv.DictReader(fh))

    results_rows: list[dict] = []
    split_stats: dict[str, Counter[str]] = {"dev": Counter(), "test": Counter()}
    quality_counts: Counter[str] = Counter()
    overall_match = 0
    overall_abstained = 0

    for row in manifest_rows:
        cid = row["capture_id"]
        split = row["split"]
        lighting = row["lighting"]
        panel = row["pack_panel"]
        gt_verdict = _ground_truth_verdict(row["ground_truth_text"])
        fname = _extract_filename(row["notes"])
        img_path = IMG_DIR / fname

        ocr = run_ocr_image(img_path, lang="eng")
        eng = evaluate_text(
            ocr["raw_text"],
            rules,
            read_quality=ocr["read_quality"],
            ocr_latency_s=ocr["latency_s"],
        )

        abstained = (
            ocr["read_quality"] in ("PARTIAL_READ", "UNREADABLE")
            or eng["ui_band"] == "[WARNING / AMBER]"
        )
        # Mechanical agreement on Track A ingredient status vs clean-pack ground truth
        matched = eng["ingredient_status"] == gt_verdict
        if matched:
            overall_match += 1
            split_stats[split]["match"] += 1
        else:
            split_stats[split]["mismatch"] += 1
        if abstained:
            overall_abstained += 1
            split_stats[split]["abstained"] += 1
        split_stats[split]["total"] += 1
        quality_counts[ocr["read_quality"]] += 1

        results_rows.append(
            {
                "capture_id": cid,
                "split": split,
                "lighting": lighting,
                "pack_panel": panel,
                "ground_truth_verdict": gt_verdict,
                "ocr_char_count": len(ocr["raw_text"]),
                "read_quality": ocr["read_quality"],
                "mean_conf": ocr["mean_conf"],
                "min_conf": ocr["min_conf"],
                "engine_verdict": f"{eng['ingredient_status']} [{eng['ui_band']}]",
                "match_status": "MATCH" if matched else "MISMATCH",
                "abstained_y_n": "Y" if abstained else "N",
                "latency_s": eng["latency_s"],
            }
        )

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(results_rows[0].keys()))
        writer.writeheader()
        writer.writerows(results_rows)

    total = len(results_rows)
    acc = (overall_match / total * 100.0) if total else 0.0
    abst_rate = (overall_abstained / total * 100.0) if total else 0.0
    dev_t = split_stats["dev"]["total"]
    dev_m = split_stats["dev"]["match"]
    test_t = split_stats["test"]["total"]
    test_m = split_stats["test"]["match"]

    md_lines = [
        "# D2 Physical Capture OCR & Engine Evaluation Summary",
        "",
        f"**Total Images Evaluated:** `{total}` (`dev = {dev_t}`, `test = {test_t}`)",
        f"**Rulepack Mode:** `{rules['rulepack_version']}` (**`DRAFT` / non-legal-verified**; production `engine/rules/*.json` remain `entries=0`, `legal_verified=False`)",
        "**Ground-Truth Labeller:** `vision_assisted_draft` (direct visual inspection, zero OCR used — **pending human spot-check**)",
        "",
        "## Headline Metrics",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| **Overall Track A Agreement (`ingredient_status == ground_truth_verdict`)** | **`{overall_match} / {total}` (`{acc:.1f}%`)** |",
        f"| **`dev` Split Agreement** | **`{dev_m} / {dev_t}`** (`{(dev_m / dev_t * 100.0) if dev_t else 0.0:.1f}%`) |",
        f"| **`test` Split Agreement** | **`{test_m} / {test_t}`** (`{(test_m / test_t * 100.0) if test_t else 0.0:.1f}%`) |",
        f"| **OCR Quality Gate Breakdown** | `{dict(sorted(quality_counts.items()))}` |",
        f"| **Conservative Abstention Rate (`PARTIAL_READ`/`UNREADABLE` or `[WARNING / AMBER]`)** | **`{overall_abstained} / {total}` (`{abst_rate:.1f}%`)** |",
        "",
        "## Per-Image Results",
        "",
        "| `capture_id` | `split` | `lighting` | `pack_panel` | `gt` | `chars` | `read_quality` | `mean/min` | `engine_verdict` | `match` | `abstained` |",
        "|---|---|---|---|---|---:|---|---|---|---|---|",
    ]
    for r in results_rows:
        md_lines.append(
            f"| `{r['capture_id']}` | `{r['split']}` | `{r['lighting']}` | `{r['pack_panel']}` | "
            f"`{r['ground_truth_verdict']}` | `{r['ocr_char_count']}` | `{r['read_quality']}` | "
            f"`{r['mean_conf']}/{r['min_conf']}` | `{r['engine_verdict']}` | `{r['match_status']}` | `{r['abstained_y_n']}` |"
        )
    md_lines.extend(
        [
            "",
            "## Explicit Caveats",
            "- All 18 photographed packs are **clean OTC cosmetics** (moisturizers, sunscreens, cleansers, body lotions/butters) — this evaluates **false-positive/collision resistance and OCR quality gating**, not positive recall on real Schedule H steroid tubes.",
            "- Ground truth is **`vision_assisted_draft`** (independent of OCR, pending human spot-check).",
            "- Rulepack is **`0.1.0-UNVERIFIED-SMOKE` / `DRAFT`** (production `engine/rules/*.json` remain `entries=0`, `legal_verified=False`).",
        ]
    )
    OUT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"Evaluated {total} images -> {OUT_CSV}")
    print(f"Overall: {overall_match}/{total} ({acc:.1f}%) | dev: {dev_m}/{dev_t} | test: {test_m}/{test_t}")
    print(f"Quality: {dict(sorted(quality_counts.items()))} | Abstained: {overall_abstained}/{total} ({abst_rate:.1f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
