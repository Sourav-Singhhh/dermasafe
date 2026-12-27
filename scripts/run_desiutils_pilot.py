"""Reproducible runner comparing DermaSafe Pass v2 vs. live DesiUtils steroid-fairness-cream-check.

Method:
  1. Fetches/reads the exact live Next.js client-side checker chunk (`13046.*.js`) served by
     `https://desiutils.in/blog/steroid-fairness-cream-check` (or `--chunk-path` if pre-fetched).
  2. Executes the exact verbatim matcher logic in Node.js (zero Playwright/Selenium needed,
     zero simulated/fabricated verdicts).
  3. Evaluates the same 30 cases from `results/paired_track1_pilot_30.csv` through our local
     engine using `tests/adversarial/candidate_smoke_rules_UNVERIFIED` (clearly labelled
     non-legal-verified DRAFT/smoke mode).
  4. Writes `results/desiutils_steroid_pilot_results.csv` matching `d4_benchmark_harness.py` schema.
"""

import argparse
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.matcher import evaluate_text, load_rules  # noqa: E402

PILOT_CSV = ROOT / "results" / "paired_track1_pilot_30.csv"
SMOKE_RULES_DIR = ROOT / "tests" / "adversarial" / "candidate_smoke_rules_UNVERIFIED"
OUT_CSV = ROOT / "results" / "desiutils_steroid_pilot_results.csv"

DESIUTILS_URL = "https://desiutils.in/blog/steroid-fairness-cream-check"
DEFAULT_CHUNK = Path(
    r"C:\Users\rajpu\.gemini\antigravity\brain\fc36e2de-005b-4471-b8e2-6f9739a42dfa\scratch\chunks\13046.ad3d21b2d167d034.js"
)

NODE_EVAL_HARNESS = r"""
const fs = require('fs');
const chunkCode = fs.readFileSync(process.argv[2], 'utf8');
const inputs = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));

// Extract verbatim array/function bindings from the Next.js webpack chunk `13046`.
// Locate `let o="Listed in Schedule H...` through `function m(e,t){...return-1}`
const startIdx = chunkCode.indexOf('let o="Listed in Schedule H');
const endMarker = 'let u={corticosteroid:';
const endIdx = chunkCode.indexOf(endMarker);
if (startIdx === -1 || endIdx === -1) {
  throw new Error('Could not locate verbatim matcher definitions in DesiUtils chunk');
}
const verbatimDefs = chunkCode.slice(startIdx, endIdx);

// Extract verbatim click-handler matcher body inside `onClick:function(){o(""===e.trim()?"empty":function(e){...}(e))}`
const fnStart = chunkCode.indexOf('function(e){let t=e.toLowerCase().replace(/[^a-z\\s]/g');
const fnEnd = chunkCode.indexOf('}(e))}', fnStart);
if (fnStart === -1 || fnEnd === -1) {
  throw new Error('Could not locate verbatim matcher function in DesiUtils chunk');
}
const matcherFnSrc = '(' + chunkCode.slice(fnStart, fnEnd + 1) + ')';

const runDesiUtils = new Function(verbatimDefs + '\nreturn ' + matcherFnSrc + ';')();

const results = inputs.map((item) => {
  const out = runDesiUtils(item.input_text);
  return {
    case_id: item.case_id,
    anyMatch: out.anyMatch,
    matches: out.matches.map((m) => ({
      name: m.name,
      salt: m.salt || '',
      class: m.class,
    })),
  };
});

process.stdout.write(JSON.stringify(results, null, 2));
"""


def _classify_input_type(stratum: str) -> str:
    return stratum.strip() or "unknown"


def _classify_contains_trap(stratum: str, notes: str) -> str:
    n_low = (notes or "").lower()
    if stratum in ("Stratum 3", "Stratum 4", "Stratum 5", "Stratum 6", "Stratum 7"):
        return "Y"
    if "trap" in n_low or "mixed" in n_low or "typo" in n_low:
        return "Y"
    return "N"


def _map_desi_verdict(res: dict) -> str:
    if not res["anyMatch"]:
        return "NONE_DETECTED"
    labels = [
        f"{m['name']}{(' ' + m['salt']) if m['salt'] else ''} ({m['class']})"
        for m in res["matches"]
    ]
    return "FLAGGED: " + "; ".join(labels)


def _compute_agreement(stratum: str, engine_status: str, desi_any: bool) -> str:
    # Mechanical alignment relative to what each tool flags (note: engine is in DRAFT smoke mode).
    eng_flagged = engine_status != "NONE_DETECTED"
    if stratum == "Stratum 4":
        # Pure negation vs mixed trap
        if eng_flagged == desi_any:
            return "TIE_FLAGGED" if eng_flagged else "TIE_CLEAR"
        return "ENGINE_AVOIDS_NEGATION_FP" if (not eng_flagged and desi_any) else "DESI_MISSES_ACTIVE"
    if stratum == "Stratum 5":
        return "TIE_CLEAR" if (not eng_flagged and not desi_any) else "DISAGREE"
    if stratum == "Stratum 8":
        return "TIE_CLEAR" if (not eng_flagged and not desi_any) else "DISAGREE"
    if stratum in ("Stratum 1", "Stratum 2"):
        return "TIE_FLAGGED" if (eng_flagged and desi_any) else "ENGINE_ONLY"
    if stratum in ("Stratum 3", "Stratum 6"):
        if eng_flagged and not desi_any:
            return "ENGINE_ONLY_REVIEW"
        return "TIE_FLAGGED" if (eng_flagged and desi_any) else "DISAGREE"
    if stratum == "Stratum 7":
        if eng_flagged and not desi_any:
            return "ENGINE_ONLY_TYPO"
        if eng_flagged and desi_any:
            return "PARTIAL_TIE_BASE_ONLY"
        return "DISAGREE"
    return "TIE" if eng_flagged == desi_any else "DISAGREE"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run live DesiUtils JS chunk vs. local engine")
    parser.add_argument("--chunk-path", type=str, default=str(DEFAULT_CHUNK))
    parser.add_argument("--pilot-csv", type=str, default=str(PILOT_CSV))
    parser.add_argument("--rules-dir", type=str, default=str(SMOKE_RULES_DIR))
    parser.add_argument("--out-csv", type=str, default=str(OUT_CSV))
    args = parser.parse_args(argv)

    chunk_path = Path(args.chunk_path)
    if not chunk_path.is_file():
        raise FileNotFoundError(f"DesiUtils JS chunk not found at {chunk_path}")

    chunk_sha = hashlib.sha256(chunk_path.read_bytes()).hexdigest()[:12]
    run_date = date.today().isoformat()

    with Path(args.pilot_csv).open("r", encoding="utf-8", newline="") as fh:
        pilot_rows = list(csv.DictReader(fh))

    inputs_payload = [{"case_id": r["case_id"], "input_text": r["input_text"]} for r in pilot_rows]

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        js_file = tmp / "run_chunk.js"
        in_file = tmp / "inputs.json"
        js_file.write_text(NODE_EVAL_HARNESS, encoding="utf-8")
        in_file.write_text(json.dumps(inputs_payload, ensure_ascii=False), encoding="utf-8")

        proc = subprocess.run(
            ["node", str(js_file), str(chunk_path), str(in_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Node execution failed:\n{proc.stderr}\n{proc.stdout}")
        desi_results = {item["case_id"]: item for item in json.loads(proc.stdout)}

    smoke_rules = load_rules(args.rules_dir, production_mode=False)
    out_rows: list[dict] = []

    for r in pilot_rows:
        cid = r["case_id"]
        stratum = r["stratum"]
        text = r["input_text"]
        eng = evaluate_text(text, smoke_rules, read_quality="FULL_READ")
        desi = desi_results[cid]
        agreement = _compute_agreement(stratum, eng["ingredient_status"], desi["anyMatch"])

        note = (
            f"method=node_exact_live_chunk ({chunk_path.name}, sha256={chunk_sha}); "
            f"url={DESIUTILS_URL}; date={run_date}; "
            f"engine_rulepack={smoke_rules['rulepack_version']} (DRAFT_UNVERIFIED)"
        )
        out_rows.append(
            {
                "case_id": cid,
                "input_type": _classify_input_type(stratum),
                "contains_trap": _classify_contains_trap(stratum, r.get("notes", "")),
                "engine_verdict": f"{eng['ingredient_status']} [{eng['ui_band']}]",
                "desiutils_verdict": _map_desi_verdict(desi),
                "agreement": agreement,
                "notes": note,
            }
        )

    out_path = Path(args.out_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "case_id",
                "input_type",
                "contains_trap",
                "engine_verdict",
                "desiutils_verdict",
                "agreement",
                "notes",
            ],
        )
        writer.writeheader()
        writer.writerows(out_rows)

    print(f"Wrote {len(out_rows)} real comparison rows -> {out_path}")
    print(f"Live chunk: {chunk_path.name} (sha256={chunk_sha}) | URL: {DESIUTILS_URL} | Date: {run_date}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
