# DermaSafe Pass v2 — Local-First Prototype & Gate 0 Handoff

## Scope & Privacy Constraints
- **Local-first, offline-only:** Python 3.13 standard library + `pytesseract==0.3.13` + `pillow==12.1.0` + local Tesseract OCR (`5.4.0.20240606`).
- **Zero external dependencies at runtime:** No web framework, no external APIs, no cloud uploads, no analytics/telemetry.
- **No hardcoded law:** All 4 production rulepacks inside `engine/rules/*.json` remain empty drafts (`"legal_verified": false`, `"status": "PENDING_PRIMARY_TEXT"`) pending primary-text verification and counsel sign-off.

## Day 1 Status Snapshot
- **Tasks A1–A3.1 (Engine & Adversarial Smoke Suite):** Verified — **16 / 16** unit & governance tests PASS, **170 / 170** adversarial smoke tests PASS at `fuzzy_threshold=0.88` (with `ocr_confusable_skeletons()`, `derivative_modifier_guard`, damaged-ester guard, and `"strength missing"` wording).
- **Task A3.2 (Paired Track 1 Pilot):** Logged in `results/paired_track1_pilot_30.csv` and `results/task_a3_2_verdict.txt` (`DesiUtils`: `OUT_OF_SCOPE`; ChatGPT contradictions, overconfident clears, silent autocorrects, and Gate 0 FDC misses recorded).
- **Gate 0 Regulatory Tracker (`gate0/gate0_tracker.csv`):** **10 / 18** `VERIFIED_PRIMARY`, **1** `PARTIAL_HINDI_READ` (`G0-07`), **7** `PENDING`, and **0 / 18** `counsel_reviewed_y_n = "Y"`.
- **Aug 2024 Skin FDC Index (`gate0/aug2024_skin_fdc_verified_index.csv`):** 19 verified rows (all `stay_status_counsel_verified = "N"`).

## Running Locally
```powershell
python -m venv ".venv"
.\.venv\Scripts\python.exe -m pip install -r "requirements.txt"
.\.venv\Scripts\python.exe "engine\check_env.py"
.\.venv\Scripts\python.exe -m unittest discover -s "tests" -p "test_*.py" -v
.\.venv\Scripts\python.exe "tests\adversarial\run_adversarial_suite.py"
```

## Team Ownership
- **Teammate A (Technical Engine):** `engine/`, `tests/`, `results/` (maintain empty `engine/rules/*.json` until Gate 0 counsel sign-off).
- **Teammate B (Legal/Regulatory & SkinLine):** `gate0/`, `regulatory_pdfs/` (close `G0-01` true G.S.R. 277(E), `G0-04`, `G0-06`, `G0-07` English `Rule 34(7)` & `39(5)(a)`, `G0-09`, `G0-14`, `G0-15`, and counsel review of Q1–Q15 in `gate0/consultant_questions.md`). Do **not** place volunteer photos inside this repository.
- **Teammate C (Field Interviews & Channels):** Offline interviews, channel validation, and manual paired Track 1 test logs (keep raw human/volunteer photos out of Git).
