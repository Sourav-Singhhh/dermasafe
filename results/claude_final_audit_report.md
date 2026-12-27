# DermaSafe Pass v2 — Final Pre-Deliverable Accounting Report (for Claude Review)

**Audit Date:** `2026-12-27`  
**Latest Baseline Commit (pre-report):** `0fdb508`  
**Repository:** `https://github.com/Sourav-Singhhh/dermasafe.git` (`main`)

---

## 1. Executive Status & Zero-Outreach Round 1 Compliance
- **Unit & governance tests:** **`19 / 19` PASS** (`0.405s`, Python `unittest` discovery on `tests\`).
- **Adversarial smoke suite (`0.88`):** **`170 / 170` PASS** (`0` failing cases; `0` negation FPs; `0` collision FPs; `0` Stratum 3 → `PROHIBITED_FDC` leaks; `0` authoritative leaks; `0` brand-swap mismatches; `results/task_a3_summary.txt`).
- **D2 manifest validation:** **`VALID manifest: 18 rows`** (`0` `TODO_HUMAN_LABEL`, `0` duplicates).
- **Production rulepacks (`engine/rules/*.json`):** All 4 remain **empty drafts** (`rulepack_version=0.0.1-draft`, `legal_verified=False`, `status=PENDING_PRIMARY_TEXT`, `entries=0`).
- **Gate 0 counsel review:** **`0 / 18`** rows flipped (`counsel_reviewed_y_n=='Y'` count = `0`; `VERIFIED_PRIMARY=10`, `PARTIAL_HINDI_READ=1`, `PENDING=7`).
- **Git hygiene:** **`ZERO`** tracked images, `.zip` archives, or `.env`/secret files. Brandstorm mission PDF (`.gitignore:17`) and `dataset_a_physical/*` (`.gitignore:10`) remain ignored. Only `results/task_a2_sample_dermocard.html` carries a timestamp-only unstaged diff.
- **Round 1 Zero-Outreach Compliance (`D17` — `ZERO_OUTREACH_ROUND_1`):** Clinician interviews, consumer `n >= 20` survey, 5-person mockup comprehension check, and formal counsel review are **zero-collected**, explicitly marked **`UNVALIDATED`**, and deferred to post-Round 1. Public threads/reviews (`notes/public_threads_evidence_log.md`) are logged strictly as qualitative secondary anecdotes.

---

## 2. Verified Repository Inventory

| Group | Path | Lines | Bytes | Notes |
|---|---|---:|---:|---|
| **Rulepacks** | `engine/rules/schedule_h_classes.json` | — | — | `0.0.1-draft`, `legal_verified=False`, `entries=0` |
| **Rulepacks** | `engine/rules/banned_fdc_exact.json` | — | — | `0.0.1-draft`, `legal_verified=False`, `entries=0` |
| **Rulepacks** | `engine/rules/review_required_terms.json` | — | — | `0.0.1-draft`, `legal_verified=False`, `entries=0` |
| **Rulepacks** | `engine/rules/class_markers.json` | — | — | `0.0.1-draft`, `legal_verified=False`, `entries=0` |
| **Governance** | `gate0/gate0_tracker.csv` | `19` | `6630` | `18` data rows: `10` `VERIFIED_PRIMARY`, `1` `PARTIAL_HINDI_READ`, `7` `PENDING`, `0` counsel-reviewed |
| **Governance** | `gate0/aug2024_skin_fdc_verified_index.csv` | `20` | `2392` | `19` verified Aug 2024 S.O. rows; all `stay_status_counsel_verified=N` |
| **Governance** | `gate0/primary_source_checklist.md` | `30` | `6186` | `22` claim-bearing rules: `COUNSEL_REVIEWED=0`, `PRIMARY_TEXT_VERIFIED=11`, `DRAFT=11` |
| **Governance** | `gate0/jan6_gate_criteria.md` | `27` | `2625` | Pre-committed Gate B criteria |
| **Governance** | `counsel/expert_packet_q1_q5.md` | `31` | `3434` | Informal opinion packet, reply-by `2027-01-08` |
| **Notes** | `notes/claims_ledger.md` | `28` | `6705` | `C1–C10` + exact D3 intended-use sentence |
| **Notes** | `notes/gate_b_decision_template.md` | `37` | `2368` | FULL / NARROWED / FATAL evaluation blocks |
| **Notes** | `notes/decision_log.md` | `33` | `5527` | Locked `D1–D17` (`D17 = ZERO_OUTREACH_ROUND_1`) |
| **Notes** | `notes/public_threads_evidence_log.md` | `13` | `3191` | `6` qualitative secondary rows (`2026-12-27`) |
| **Notes** | `notes/rubric.md` | `58` | `4226` | Official Brandstorm 2027 rubric extracted from mission PDF |
| **Notes** | `notes/team_status.md` | `22` | `1401` | Sourav Singh, Aditi, Sanyam + open `NOT SPECIFIED` portal checks |
| **Notes** | `notes/desiutils_verification.md` | `21` | `1599` | Food tool `OUT_OF_SCOPE`; steroid checker `IN_SCOPE COMPETITOR` |
| **Notes** | `notes/competitor_landscape.md` | `31` | `3463` | DermaSafe vs. DesiUtils steroid checker vs. ChatGPT |
| **Notes** | `notes/secondary_evidence_brief.md` | `60` | `5429` | 4 peer-reviewed Indian dermatology studies |
| **Notes** | `notes/sustainability_and_inclusivity_analysis.md` | `22` | `2234` | Sustainability=`UNRESOLVED WEAKNESS`; Inclusivity=`UNVALIDATED` |
| **Notes** | `notes/skinline_protocol_checklist.md` | `22` | `1909` | Offline consent/lighting/privacy checklist (`NOT TESTED`) |
| **Notes** | `field/outreach_and_form_plan.md` | `33` | `3081` | Deferred post-Round 1 (`UNVALIDATED_FIELD`) |
| **Scripts** | `scripts/d1_text_trap_harness.py` | `76` | `2912` | Non-legal mechanical trap runner |
| **Scripts** | `scripts/d2_capture_manifest.py` | `88` | `2890` | Manifest `--init` / `--validate` |
| **Scripts** | `scripts/d4_benchmark_harness.py` | `58` | `2243` | Repeatable D4 summarizer |
| **Scripts** | `scripts/run_desiutils_pilot.py` | `221` | `8719` | Executes exact live DesiUtils JS chunk `13046.ad3d21b2d167d034.js` in Node.js |
| **Scripts** | `scripts/run_llm_consistency_pilot.py` | `247` | `8455` | `--live` Gemini REST runner (stdlib only, no keys logged) |
| **Scripts** | `scripts/run_d2_capture_eval.py` | `168` | `7372` | 18-image local OCR + engine evaluation |
| **Scripts** | `scripts/ocr_preprocess_eval.py` | `230` | `8537` | Pillow-only 4-pipeline OCR experiment |
| **Results** | `results/desiutils_steroid_pilot_results.csv` | `31` | `9592` | `30` live comparison rows |
| **Results** | `results/d4_llm_consistency_results.csv` | `11` | `2098` | `10` live rows × `3` runs |
| **Results** | `results/d4_benchmark_summary.md` | `51` | `4940` | Combined D4 summary |
| **Results** | `results/d2_capture_manifest_template.csv` | `19` | `5438` | `18` vision-assisted rows |
| **Results** | `results/d2_capture_eval_results.csv` | `19` | `2466` | `18` row-level OCR/engine results |
| **Results** | `results/d2_capture_eval_summary.md` | `43` | `4595` | D2 metrics summary |
| **Results** | `results/task_a3_summary.txt` | `27` | `1105` | `170/170` adversarial smoke summary |
| **Results** | `results/ocr_preprocess_comparison.csv` | `25` | `4127` | `24` rows (`6` packs × `4` pipelines) |

---

## 3. Benchmark & Evaluation Ledger

| Evaluation | Sample / Design | Headline Verified Result | Mandatory Caveats |
|---|---|---|---|
| **Adversarial Smoke (`task_a3_summary.txt`)** | `170` synthetic strings across `8` strata (`fuzzy_threshold=0.88`) | **`170 / 170` PASS** (`0` negation FPs, `0` collision FPs, `0` `PROHIBITED_FDC` leaks, `0` brand-swap mismatches) | `0.1.0-UNVERIFIED-SMOKE` / `DRAFT` rules only; **not** statutory accuracy |
| **D4 Part 1 — Live DesiUtils Steroid Checker (`1f8db85`)** | `n = 30` pilot cases via live chunk `13046.ad3d21b2d167d034.js` (`sha256=6e77e2f6d9a4`) | **`17` ties** (`9` flagged + `8` clear), **`3` partial ties** (`S7_17`–`S7_19` base only), **`1` negation FP avoided** (`S4_04`), **`1` OCR digit-swap catch** (`S7_11`), **`1` non-steroid FDC** (`S2_09`), **`7` review-boundary catches** (`S3_*`, `S6_*`) | Engine ran in `0.1.0-UNVERIFIED-SMOKE` / `DRAFT` mode; ties reported honestly as ties |
| **D4 Part 2 — Live LLM Consistency (`32b6837`)** | `gemini-3.5-flash-lite`, `temp=0.7`, `n = 10 × 3` runs (`30` live calls) | **`5 / 10` `CONSISTENT`** (`50%`), **`5 / 10` `CONTRADICTION`** (`50%`) — drifted cases: `S2_09`, `S3_14`, `S4_04`, `S5_01`, `S6_01` | Single model/temperature snapshot; **not** cross-model benchmark |
| **D2 — Physical Capture OCR (`0fdb508`)** | `n = 18` real OTC cosmetic packs (`dev=6`, `test=12`) | **`18 / 18` (`100.0%`) zero-FP Track A agreement**; quality: `FULL_READ=1`, `PARTIAL_READ=14`, `UNREADABLE=3`; abstained **`18 / 18` (`100.0%`)** | **`vision_assisted_draft`** ground truth pending human spot-check; **0 real Schedule H steroid tubes tested** (zero positive-recall proof yet); `0.1.0-UNVERIFIED-SMOKE` / `DRAFT` rules |
| **OCR Preprocessing (`e7afaaf`)** | `6` packs × `4` Pillow-only pipelines | `gray_upscale_2x` boosted `1.03.38 PM` (`64.93 → 78.68`, `+13.75`); `clahe_adaptive` degraded glossy tubes to `UNREADABLE` | `0 / 6` reached `FULL_READ` under any pipeline |

---

## 4. Known Gaps, Risks & Unresolved Items (Pre-Jan 6 Gate B / Jan 10 Freeze)
- **`PENDING` Legal / Primary-Text Gaps:**
  - `G0-01`: `gsr277e_2018.pdf` downloaded from `www.cdsco.gov.in` actually contains `G.S.R. 153(E)` — true `G.S.R. 277(E)` still needed from `egazette.gov.in`.
  - `G0-07`: English pp.66–136 of `cosmetics_rules_2020_gsr763e.pdf` pending local check (`Rule 34(7)` `<` vs `<=`; `Rule 39(5)(a)` `70 ppm`).
  - Active court-stay status on all `19` Aug 2024 FDC rows (`stay_status_counsel_verified=N`), `G0-04`, `G0-06`, `G0-09`, `G0-14`, `G0-15` (June 2026 `S.O. 3068(E)–3083(E)`), `G0-18`, arbutin Note 4 (`Q1`/`Q12`), tretinoin Note 2 (`Q15`), and `S.O. 3317(E)` literal Gazette typos (`Q9`).
  - `0 / 18` rows in `gate0/gate0_tracker.csv` are counsel-reviewed.
- **`UNVALIDATED` Field & Technical Gaps:**
  - **Zero positive-recall proof on real Schedule H steroid tubes** in D2 (all 18 photographed packs are clean OTC cosmetics).
  - **D2 ground truth is `vision_assisted_draft`** — pending quick human spot-check.
  - **Hindi/Marathi OCR traineddata not installed** (only `eng` and `osd` present).
  - **Sustainability = `UNRESOLVED WEAKNESS`** (compute/hosting/print/e-waste trade-offs unmeasured); **Inclusivity = `UNVALIDATED`**.
  - **Clinician/pharmacist DermoCard preference, consumer `n>=20` survey, and 5-person mockup comprehension** = **`UNVALIDATED`** (`ZERO_OUTREACH_ROUND_1`).
  - **Portal checks (`NOT SPECIFIED` in mission PDF):** Exact India submission deadline/time zone and participant AI-use disclosure rules (`notes/team_status.md`).
  - **Public thread permalinks:** Reddit, PharmEasy, and Dr. Bhawuk Dhir entries in `notes/public_threads_evidence_log.md` still need direct browser permalinks copied manually.

---

## 5. Review Checklist for Claude (Before Drafting 3 Slides, 5 Team Answers & 3-Min Video Script)
1. **Gate B posture (`notes/gate_b_decision_template.md`):** Given `ZERO_OUTREACH_ROUND_1`, `0/18` counsel-reviewed, and `0` real Schedule H positive tubes in D2, confirm **NARROWED GO** framing across all 3 slides (no overclaiming statutory accuracy, sustainability, or clinician preference).
2. **Slide 1–3 claim discipline (`notes/claims_ledger.md`):** Confirm every claim cited on Slides 1–3 uses its verified tag (`PRIMARY_TEXT_VERIFIED` / `SECONDARY_ONLY` / `VERIFIED_LOCAL_TEST` / `UNVALIDATED`) and omits all forbidden words (`safe`, `cleared`, `approved`, `verified`, `illegal`, `misbranded`, `diagnoses`).
3. **D3 intended-use boundary (`CDSCO/MD/GD/MDSW/01/2026`):** Confirm exact non-diagnostic D3 wording stays intact with zero monitoring, screening, or treatment claims.
4. **D4 honest framing:** Confirm **17/30 ties** vs. DesiUtils are presented transparently alongside the real deltas (`S4_04` negation FP, `S7_11`/`S7_17`–`S7_19` OCR damage, `5/10` Gemini contradiction rate at `temp=0.7`).
5. **5 Team-Criteria Answers & 3-Min Video (`notes/rubric.md`, `notes/team_status.md`):** Confirm speaking-role splits across **Sourav Singh, Aditi, and Sanyam** (everyone speaks, exact 3 min `mp4`, `50MB max`) and genuine answers to **Judgment, Resilience, Ambition, Empathy, Learning Agility** grounded in real hurdles (e.g., `G0-01` server swap, `PARTIAL_READ` OCR reality, `ZERO_OUTREACH_ROUND_1` honesty pivot).
6. **Final portal check before upload:** Confirm exact India deadline/time zone and participant AI-use disclosure rules on `brandstorm.loreal.com`.
