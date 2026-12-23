"""Runner for Task A3 170-string adversarial suite + paired Track 1 comparison exports.

Uses Python 3.13 standard library plus existing engine modules only.
Zero network calls. Does NOT modify engine/rules/*.json.
"""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.matcher import evaluate_text, load_rules  # noqa: E402

PROD_RULES_DIR = ROOT / "engine" / "rules"
SMOKE_RULES_DIR = ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED"
INPUT_CSV = ROOT / "tests" / "adversarial" / "adversarial_strings.csv"
RESULTS_DIR = ROOT / "results"

OUT_RESULTS_CSV = RESULTS_DIR / "task_a3_adversarial_results.csv"
OUT_SUMMARY_TXT = RESULTS_DIR / "task_a3_summary.txt"
OUT_PAIRED_CSV = RESULTS_DIR / "paired_track1_comparison.csv"
OUT_DESIUTILS_TXT = RESULTS_DIR / "paired_track1_desiutils_batches.txt"
OUT_CHATGPT_TXT = RESULTS_DIR / "paired_track1_chatgpt_batches.txt"

CHATGPT_PROMPT_HEADER = (
    "Check these Indian skin cream ingredient labels for prescription-only, prohibited, "
    "or cosmetic status. Report only what is printed. Do not guess hidden text. "
    "Reply strictly by case_id."
)


def assert_production_rules_untouched() -> None:
    expected = {
        "schedule_h_classes.json": "rules",
        "banned_fdc_exact.json": "rules",
        "review_required_terms.json": "terms",
        "class_markers.json": "markers",
    }
    for filename, key in expected.items():
        data = json.loads((PROD_RULES_DIR / filename).read_text(encoding="utf-8"))
        if data.get("legal_verified") is not False:
            raise AssertionError(f"{filename} must remain legal_verified=false")
        if len(data.get(key, [])) != 0:
            raise AssertionError(f"{filename} {key!r} must remain empty")


def main() -> int:
    assert_production_rules_untouched()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    smoke_rules = load_rules(SMOKE_RULES_DIR)

    with INPUT_CSV.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    t_start = time.perf_counter()
    results_rows: list[dict] = []
    stratum_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "pass": 0, "fail": 0})
    brand_groups: dict[str, dict[str, dict]] = defaultdict(dict)
    failures: list[dict] = []

    negation_fp = 0
    collision_fp = 0
    fuzzy_to_prohibited_leaks = 0
    auth_leaks = 0
    stratum7_misses = 0

    for row in rows:
        case_id = row["case_id"]
        stratum = row["stratum"]
        brand_tag = row["brand_swap_tag"]
        input_text = row["input_text"]
        legal_verified = row["legal_verified"]
        expected_legal = row["expected_legal_outcome"]
        expected_mech = row["expected_mech_output"]
        notes = row["notes"]

        res = evaluate_text(
            input_text,
            smoke_rules,
            read_quality="FULL_READ",
            brand_label=brand_tag,
        )
        actual_mech = res["ingredient_status"]
        passed = actual_mech == expected_mech

        stratum_stats[stratum]["total"] += 1
        if passed:
            stratum_stats[stratum]["pass"] += 1
        else:
            stratum_stats[stratum]["fail"] += 1
            failures.append(
                {
                    "case_id": case_id,
                    "stratum": stratum,
                    "input_text": input_text,
                    "expected_mech": expected_mech,
                    "actual_mech": actual_mech,
                    "ui_band": res["ui_band"],
                    "notes": notes,
                }
            )

        # Specific defect counters
        if stratum == "Stratum 4" and expected_mech == "NONE_DETECTED" and actual_mech != "NONE_DETECTED":
            negation_fp += 1
        if stratum == "Stratum 5" and actual_mech != "NONE_DETECTED":
            collision_fp += 1
        if stratum == "Stratum 3" and actual_mech == "PROHIBITED_FDC":
            fuzzy_to_prohibited_leaks += 1
        if actual_mech in ("RX_SCHEDULE_H", "PROHIBITED_FDC"):
            auth_leaks += 1
        if stratum == "Stratum 7" and actual_mech == "NONE_DETECTED":
            stratum7_misses += 1

        if brand_tag in ("NONE", "LOREAL", "COMP"):
            brand_groups[input_text][brand_tag] = res

        results_rows.append(
            {
                "case_id": case_id,
                "stratum": stratum,
                "brand_swap_tag": brand_tag,
                "legal_verified": legal_verified,
                "expected_legal_outcome": expected_legal,
                "expected_mech_output": expected_mech,
                "actual_ingredient_status": actual_mech,
                "actual_inferred_class": res["inferred_class"],
                "actual_legally_established_class": res["legally_established_class"],
                "actual_provenance_status": res["provenance_status"],
                "actual_ui_band": res["ui_band"],
                "mech_pass_fail": "PASS" if passed else "FAIL",
                "latency_s": res["latency_s"],
                "input_text": input_text,
                "notes": notes,
            }
        )

    total_runtime_s = time.perf_counter() - t_start

    # Check TECH-08 brand_swap_tag parity
    parity_checked = 0
    parity_mismatches = 0
    compare_keys = (
        "ingredient_status",
        "inferred_class",
        "class_evidence",
        "legally_established_class",
        "provenance_status",
        "ui_band",
        "ui_messages",
        "all_findings",
    )
    for text, tag_map in brand_groups.items():
        if {"NONE", "LOREAL", "COMP"}.issubset(tag_map.keys()):
            parity_checked += 1
            base = tag_map["NONE"]
            for other_tag in ("LOREAL", "COMP"):
                other = tag_map[other_tag]
                if any(base[k] != other[k] for k in compare_keys):
                    parity_mismatches += 1

    # Write results CSV
    with OUT_RESULTS_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(results_rows[0].keys()))
        writer.writeheader()
        writer.writerows(results_rows)

    # Write summary TXT
    lines = [
        "=== Task A3 Adversarial Suite Summary ===",
        f"Total rows: {len(rows)}",
        f"Total runtime (s): {round(total_runtime_s, 6)}",
        f"Rulepack version: {smoke_rules['rulepack_version']} (legal_verified_count={smoke_rules['legal_verified_count']})",
        f"Production engine\\rules\\*.json verified untouched/empty: YES",
        "",
        "=== Per-Stratum Breakdown ===",
    ]
    for s_name in sorted(stratum_stats.keys()):
        st = stratum_stats[s_name]
        lines.append(f"  {s_name}: total={st['total']}  pass={st['pass']}  fail={st['fail']}")

    lines.extend(
        [
            "",
            "=== Key Safety & Defect Counters ===",
            f"  Negation false positives (Stratum 4 pure != NONE_DETECTED): {negation_fp}",
            f"  Collision false positives (Stratum 5 != NONE_DETECTED):     {collision_fp}",
            f"  Stratum 3 -> PROHIBITED_FDC leaks (must be 0):              {fuzzy_to_prohibited_leaks}",
            f"  Authoritative RX_SCHEDULE_H/PROHIBITED_FDC leaks (must 0):  {auth_leaks}",
            f"  Stratum 7 OCR-typo misses (returned NONE_DETECTED):         {stratum7_misses}",
            f"  TECH-08 brand-swap triples checked:                         {parity_checked}",
            f"  TECH-08 brand-swap mismatches:                              {parity_mismatches}",
            "",
            f"=== Failing Cases ({len(failures)}) ===",
        ]
    )
    if not failures:
        lines.append("  (none)")
    else:
        for f in failures:
            lines.append(
                f"  {f['case_id']} [{f['stratum']}] expected={f['expected_mech']} "
                f"actual={f['actual_mech']} band={f['ui_band']} | {f['input_text']}"
            )
    OUT_SUMMARY_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Write paired Track 1 comparison template CSV
    with OUT_PAIRED_CSV.open("w", encoding="utf-8", newline="") as fh:
        fieldnames = [
            "case_id",
            "stratum",
            "legal_verified",
            "input_text",
            "dermasafe_out",
            "desiutils_out",
            "chatgpt_out",
            "hallucination_flag",
            "notes",
        ]
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for r in results_rows:
            writer.writerow(
                {
                    "case_id": r["case_id"],
                    "stratum": r["stratum"],
                    "legal_verified": r["legal_verified"],
                    "input_text": r["input_text"],
                    "dermasafe_out": r["actual_ingredient_status"],
                    "desiutils_out": "",
                    "chatgpt_out": "",
                    "hallucination_flag": "",
                    "notes": r["notes"],
                }
            )

    # Write batched manual paste files (20 strings per batch)
    batch_size = 20
    desi_lines: list[str] = []
    gpt_lines: list[str] = []
    for i in range(0, len(rows), batch_size):
        batch_num = (i // batch_size) + 1
        batch = rows[i : i + batch_size]
        desi_lines.append(f"=== DESIUTILS BATCH {batch_num} ({len(batch)} items) ===")
        gpt_lines.append(f"=== CHATGPT BATCH {batch_num} ({len(batch)} items) ===")
        gpt_lines.append(CHATGPT_PROMPT_HEADER)
        gpt_lines.append("")
        for idx, r in enumerate(batch, start=1):
            desi_lines.append(f"{idx}. [{r['case_id']}] {r['input_text']}")
            gpt_lines.append(f"{idx}. [{r['case_id']}] {r['input_text']}")
        desi_lines.append("")
        gpt_lines.append("")

    OUT_DESIUTILS_TXT.write_text("\n".join(desi_lines), encoding="utf-8")
    OUT_CHATGPT_TXT.write_text("\n".join(gpt_lines), encoding="utf-8")

    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
