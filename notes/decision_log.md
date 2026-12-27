# DermaSafe Pass v2 — Decision Log (D1–D16)

**Updated:** Dec 24, 2026  
**Scope:** Locked architectural, legal-governance, and evaluation decisions for the prototype and Brandstorm 2027 submission prep.

---

## Locked Decisions (D1–D16)

| ID | Decision | Status | Rationale / Reference |
|---|---|---|---|
| `D1` | **Primary-text rulepack gate:** All 4 production JSONs in `engine/rules/*.json` stay empty with `legal_verified: false` until primary Gazette text and counsel review conclude. | LOCKED | Prevents unverified statutory claims (`tests/test_engine_and_governance.py`). |
| `D2` | **Held-out real-pack OCR test:** Ground truth must be transcribed **before** running local OCR on held-out photos. | LOCKED | Prevents post-hoc label tuning (`gate0/jan6_gate_criteria.md`). |
| `D3` | **Exact intended-use / MDSW boundary statement:** Tracked explicitly alongside D1, D2, and D4; strictly non-diagnostic, product-level label reader (no diagnosis, monitoring, alerting, or treatment recommendation). | LOCKED | `CDSCO/MD/GD/MDSW/01/2026` (`G0-16`, `notes/claims_ledger.md`). |
| `D4` | **Competitor & LLM consistency runs:** Test verified benchmark subset against DesiUtils steroid/fairness-cream checker (`IN_SCOPE COMPETITOR`) and repeated LLM chats. | LOCKED | `notes/desiutils_verification.md`; `notes/competitor_landscape.md`. |
| `D5` | **Local-first, offline-only stack:** Python 3.13 stdlib + `pytesseract==0.3.13` + `pillow==12.1.0` + local Tesseract (`5.4.0.20240606`); zero web frameworks, APIs, cloud uploads, or telemetry. | LOCKED | Minimizes DPDP exposure (`results/task_a1_env_check.txt`). |
| `D6` | **Zero hardcoded Indian law in `.py` files:** All rule data lives in external JSON rulepacks (`--rules-dir`). | LOCKED | Separates code from legal verification (`engine/matcher.py`). |
| `D7` | **Decoupled Track A & Track B:** Track A runs on every readable composition regardless of Track B packaging class (`UNDETERMINED` never suppresses a Track A hit). | LOCKED | Prevents classification evasion (`engine/matcher.py`). |
| `D8` | **Orthogonal 3-band color-independent UI mapping:** `[STOP / RED]`, `[WARNING / AMBER]`, `[INFO / BLUE-SLATE]`. | LOCKED | Accessibility & clarity (`engine/matcher.py`, `engine/dermocard.py`). |
| `D9` | **`already_prescribed` tone-only rule:** Softens UI wording only on `RX_SCHEDULE_H`, never removes findings from DermoCard HTML, and is ignored on `PROHIBITED_FDC`. | LOCKED | Safety guardrail (`engine/matcher.py`). |
| `D10` | **Neutral conflict & forbidden-word policy:** Never output `"illegal"`, `"misbranded"`, `"safe"`, `"approved"`, `"cleared"`, or `"diagnoses"`, and zero ads/brand upsells (`TECH-08`). | LOCKED | Defamation / CPA ss.82–87 risk reduction (`tests/test_engine_and_governance.py`). |
| `D11` | **Strict `PARTIAL_READ` quality gate:** Never force `FULL_READ` on noisy packs; keep `mean_conf < 75` or `min_conf < 30` gating to `PARTIAL_READ`. | LOCKED | Real-pack pilot showed 6/6 `PARTIAL_READ` (`results/real_pack_ocr_pilot.csv`). |
| `D12` | **Fuzzy threshold `0.88` + OCR-confusable skeletons + guards:** Default `fuzzy_threshold = 0.88`; `ocr_confusable_skeletons()`, `derivative_modifier_guard`, and damaged-ester guard route strictly to `REVIEW_REQUIRED` (never `PROHIBITED_FDC` or `RX_SCHEDULE_H`). | LOCKED | 16/16 unit + 170/170 adversarial PASS (`results/task_a3_summary.txt`). |
| `D13` | **Synthetic output watermark:** DermoCard HTML displays `"SYNTHETIC TEST OUTPUT — NOT VERIFIED (fixture rules only)"` whenever `rulepack_version` contains `"SYNTHETIC"`. | LOCKED | Prevents fixture results being misread as live legal output (`engine/dermocard.py`). |
| `D14` | **Raw photos & mission PDF stay out of Git:** `.gitignore` blocks `dataset_a_physical/*`, `raw_photos/`, `volunteer_photos/`, image extensions, and the Brandstorm mission PDF. | LOCKED | Privacy & repo hygiene (`.gitignore`). |
| `D15` | **Pre-committed Jan 6 Gate B rule:** If `< 2` clinicians are interviewed, mark DermoCard preference `UNVALIDATED_FIELD` and narrow claims — do **not** extend the gate. | LOCKED | Anti-drift rule (`gate0/jan6_gate_criteria.md`). |
| `D16` | **Honest sustainability & inclusivity framing:** Sustainability = `UNRESOLVED WEAKNESS` (avoid `"digital = sustainable"`); inclusivity = `UNVALIDATED` (English-only OCR currently installed; `hin`/`mar` pending). | LOCKED | Evidence honesty (`notes/sustainability_and_inclusivity_analysis.md`). |
| `D17` | **ZERO_OUTREACH_ROUND_1 policy (Master Plan v1.0 Section 12 change control):** Adopt zero-outreach for Round 1. Public threads/reviews are allowed **only** as qualitative secondary anecdotes (logged in `notes/public_threads_evidence_log.md`). Clinician interviews, consumer `n >= 20` survey, 5-person mockup comprehension checks, and counsel review are explicitly marked **`UNVALIDATED`** and deferred to post-Round 1. | LOCKED | Change control (Dec 27, 2026); zero fabricated outreach data. |

## Minor Plan Cleanups Recorded
- **T4 confidence default:** Use **image-level** OCR confidence (`mean_conf`, `min_conf`, `read_quality`) by default unless token-level weighting takes `< 1` day.
- **D3 pairing:** Keep **D3** (intended-use / MDSW & wording boundary) tracked explicitly alongside `D1`, `D2`, and `D4`.
- **Exact primary-text references:** Track `Rule 34(7)` (`<` vs `<=` in English `cosmetics_rules_2020_gsr763e.pdf`), `Rule 39(5)(a)` (`70 ppm` / `0.007%` eye-area mercury), and `Schedule H Note para 4` (`G.S.R. 408(E)` + `G.S.R. 186(E)` combined wording).
