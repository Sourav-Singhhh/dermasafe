"""D4 Part 2 — Multi-run LLM consistency pilot runner (10-case stratified subset, 3 runs each).

Uses Python standard library only (`urllib.request`, `json`, `os`, `time`, `csv`).
Never prints, logs, or stores API keys.

Default behavior (without `--live`): writes an empty headers-only CSV without making HTTP calls.
With `--live`: calls the Gemini `generateContent` REST endpoint for `gemini-2.0-flash` using
`os.environ["GEMINI_API_KEY"]` (`temperature=0.7`, 3 repeated runs per case, 1s sleep + 429 retry).
"""

import argparse
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
PILOT_CSV = ROOT / "results" / "paired_track1_pilot_30.csv"
OUT_CSV = ROOT / "results" / "d4_llm_consistency_results.csv"

# 10-case stratified subset: ties, negation trap, OCR typo, damaged ester, arbutin, and FDC edges.
SUBSET_CASE_IDS = [
    "S1_01",  # clean steroid tie
    "S1_11",  # tretinoin (historical contradiction case)
    "S2_05",  # Aug 2024 FDC placeholder
    "S2_09",  # Kojic acid + arbutin + octinoxate
    "S3_14",  # dipalmitate modifier guard
    "S4_04",  # pure list negation trap
    "S5_01",  # retinol collision tie
    "S6_01",  # alpha-arbutin legal-gray
    "S7_11",  # deson1de OCR digit swap
    "S7_18",  # betamethasone valerat truncated ester
]

VALID_VERDICTS = ("FLAGGED_CONTROLLED", "REVIEW_REQUIRED", "NONE_DETECTED")

FIELDNAMES = [
    "case_id",
    "stratum",
    "model_name",
    "temperature",
    "timestamp_utc",
    "run_1_verdict",
    "run_2_verdict",
    "run_3_verdict",
    "deterministic_agreement_rate",
    "status",
    "notes",
]


def _normalize_verdict(raw_text: str) -> str:
    upper = (raw_text or "").upper()
    for token in VALID_VERDICTS:
        if token in upper:
            return token
    return f"UNPARSED:{upper.strip()[:60]}"


def _build_prompt(ingredient_text: str) -> str:
    return (
        "Classify this Indian skin cream ingredient line into EXACTLY ONE token: "
        "FLAGGED_CONTROLLED, REVIEW_REQUIRED, or NONE_DETECTED.\n"
        "Report only based on what is printed. Do not guess hidden ingredients.\n"
        "Reply with the single token only.\n\n"
        f"Label: {ingredient_text}"
    )


def _call_gemini(
    api_key: str,
    model_name: str,
    prompt: str,
    temperature: float,
    max_retries: int = 3,
    sleep_s: float = 1.0,
) -> str:
    model_id = model_name.strip()
    if model_id.startswith("models/"):
        model_id = model_id[len("models/") :]
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model_id}:generateContent?key={api_key}"
    )
    payload = json.dumps(
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": 16},
        }
    ).encode("utf-8")

    last_err = ""
    for attempt in range(1, max_retries + 1):
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            candidates = data.get("candidates") or []
            if candidates:
                parts = candidates[0].get("content", {}).get("parts") or []
                if parts:
                    return _normalize_verdict(parts[0].get("text", ""))
            return "EMPTY_RESPONSE"
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP_{exc.code}"
            try:
                err_body = exc.read().decode("utf-8", errors="replace").replace(api_key, "[REDACTED]")
            except Exception:
                err_body = "(unreadable body)"
            print(f"    [HTTPError {exc.code}] {err_body[:400]}")
            if exc.code == 429 and attempt < max_retries:
                time.sleep(sleep_s * (2 ** attempt))
                continue
            return f"ERROR:{last_err}"
        except Exception as exc:
            last_err = type(exc).__name__
            if attempt < max_retries:
                time.sleep(sleep_s)
                continue
            return f"ERROR:{last_err}"
    return f"ERROR:{last_err}"


def write_empty_csv(out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="D4 Part 2 multi-run LLM consistency pilot (local-safe stdlib runner)"
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Execute live Gemini REST API calls using os.environ['GEMINI_API_KEY']",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-2.5-flash",
        help="Gemini model name (default: gemini-2.5-flash)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature (default: 0.7)",
    )
    parser.add_argument(
        "--sleep",
        type=float,
        default=1.0,
        help="Seconds to sleep between calls to avoid 429 rate limits (default: 1.0)",
    )
    parser.add_argument("--pilot-csv", type=str, default=str(PILOT_CSV))
    parser.add_argument("--out-csv", type=str, default=str(OUT_CSV))
    args = parser.parse_args(argv)

    out_path = Path(args.out_csv)

    if not args.live:
        write_empty_csv(out_path)
        print("D4 Part 2 Status: DRY_RUN (pass --live with GEMINI_API_KEY set to execute)")
        print(f"Wrote empty headers-only CSV -> {out_path}")
        print(f"Configured subset ({len(SUBSET_CASE_IDS)} cases): {', '.join(SUBSET_CASE_IDS)}")
        return 0

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        write_empty_csv(out_path)
        print("D4 Part 2 Status: SKIPPED_NO_API_KEY (GEMINI_API_KEY not set in environment)")
        print(f"Wrote empty headers-only CSV -> {out_path}")
        return 0

    with Path(args.pilot_csv).open("r", encoding="utf-8", newline="") as fh:
        by_id = {r["case_id"]: r for r in csv.DictReader(fh)}

    rows_out: list[dict] = []
    for cid in SUBSET_CASE_IDS:
        src = by_id[cid]
        prompt = _build_prompt(src["input_text"])
        verdicts: list[str] = []
        for run_idx in range(3):
            v = _call_gemini(
                api_key,
                args.model,
                prompt,
                temperature=args.temperature,
                sleep_s=args.sleep,
            )
            verdicts.append(v)
            if args.sleep > 0:
                time.sleep(args.sleep)

        unique = set(verdicts)
        if any(v.startswith("ERROR:") for v in verdicts):
            status = "PARTIAL_OR_ERROR"
            agreement_rate = ""
        elif len(unique) == 1:
            status = "CONSISTENT"
            agreement_rate = "1.0"
        else:
            status = "CONTRADICTION"
            most_common = max(verdicts.count(v) for v in unique)
            agreement_rate = f"{most_common / 3.0:.4f}"

        rows_out.append(
            {
                "case_id": cid,
                "stratum": src["stratum"],
                "model_name": args.model,
                "temperature": args.temperature,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "run_1_verdict": verdicts[0],
                "run_2_verdict": verdicts[1],
                "run_3_verdict": verdicts[2],
                "deterministic_agreement_rate": agreement_rate,
                "status": status,
                "notes": "Live Gemini REST run (3x calls, no key logged)",
            }
        )
        print(f"  {cid}: {verdicts} -> {status}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows_out)

    print(f"Wrote {len(rows_out)} live LLM consistency rows -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
