# Master Plan Addendum — Section 12 Change-Control (A0–A9 & UI Prototype)

**Status:** **`PHASE_2_POST_ROUND_1_DRAFT`**  
**Date:** `2026-12-27`  
**Phase Split:**
- **Phase 1 (Round 1 Freeze — Active):** Frozen `engine/` v1 (`19/19` unit tests, `170/170` adversarial smoke, `18/18` D2 clean-pack baseline, `D4` live DesiUtils + Gemini consistency benchmarks). All 4 production rulepacks in `engine/rules/*.json` stay empty (`0.0.1-draft`, `legal_verified: false`, `entries: 0`).
- **Phase 2 (Post-Round 1 Draft — Isolated Scaffolding):** `engine_v2_draft/`, `manifests/`, and `ui_prototype/` hold forward-looking specifications and static prototype assets **without modifying any frozen Phase 1 file**.

---

## 1. Hard Governance & Safety Stops
1. **D5 Local-Only Privacy Lock:** Zero cloud uploads, zero external APIs, zero analytics/telemetry in any product execution path.
2. **No Skin-Image Processing:** Capture **product packaging label text only** — never faces, lesions, skin tones, or personal identifiers (eliminates Fitzpatrick skin-tone bias and lowers MDSW risk).
3. **No Generative LLM in Any Decision Path:** LLMs are used **only** as external benchmark baselines (`D4`), never to classify, summarize, or clear a user's pack (`50%` contradiction rate observed on `gemini-3.5-flash-lite` at `temp=0.7`).
4. **No `"safe"` / `"cleared"` Product Verdicts:** Forbidden in UI strings; **zero green colors or checkmarks** anywhere in UI output.
5. **Strict Dataset Separation:** Non-physical / online listing images must carry explicit `source_type` tags and **never** mix into D2 physical-pack metrics.

---

## 2. A0–A9 Upgrade Matrix (`PHASE_2_POST_ROUND_1_DRAFT`)

| ID | Workstream | Scope | Hard Stop / Gate | Phase |
|---|---|---|---|---|
| `A0` | **Baseline Freeze** | Freeze 18-pack D2 baseline reference + post-hoc gating declaration (`manifests/d2_dev_baseline_freeze.json`). | Must not mutate Phase 1 CSVs or `engine/`. | Phase 2 Draft |
| `A1` | **Positives Manifest** | Schema for external/consented/listing positive steroid/HQ/tretinoin labels (`manifests/a1_positives_manifest_template.csv`). | Explicit `source_type` + `is_physical_pack` tags; zero raw images committed. | Phase 2 Draft |
| `A2` | **Rulepack Separation** | Keep `DRAFT` / `PRIMARY_TEXT_VERIFIED` / `COUNSEL_REVIEWED` enforcement (`engine/matcher.py` `production_mode=True`). | Production `engine/rules/*.json` locked at `entries=0`, `legal_verified=False`. | Phase 1 Locked |
| `A3` | **Capture-Quality Gate** | Blur, glare, exposure, and skew scoring (`numpy`/`opencv` optional; pure-Pillow fallback documented). | Must gate to `UNREADABLE` / `PARTIAL_READ`, never force `FULL_READ`. | Phase 2 Draft |
| `A4` | **Ingredient-Block Completeness** | Detect truncated margins (`D2_18`-style cropped edge) and missing `INGREDIENTS:` header. | Route incomplete blocks to Band B (`[WARNING / AMBER]`). | Phase 2 Draft |
| `A5` | **Multi-Frame Fusion** | Union-merge token detections across 2–3 overlapping curved-tube frames (conservative union for Band A flags). | A flag seen in **any** readable frame cannot be dropped by fusion. | Phase 2 Draft |
| `A6` | **OCR-Confusion & Alias Index** | Versioned JSON mapping of OCR digit/letter confusables and verified salt/ester aliases. | Fuzzy/confusable hits route strictly to `REVIEW_REQUIRED` (never authoritative). | Phase 2 Draft |
| `A7` | **Latency & Timing Budgets** | Target `< 1500 ms` total per frame (`timings_ms` broken down by decode, preprocess, OCR, normalize, match). | Report real measured percentiles; no fabricated benchmarks. | Phase 2 Draft |
| `A8` | **`hin` / `mar` Traineddata Plan** | Add Hindi (`hin`) and Marathi (`mar`) Tesseract traineddata with mixed-script evaluation set. | Label English-only until traineddata is installed & benchmarked. | Phase 2 Draft |
| `A9` | **Schema v2 & Golden Tests** | Structured output contract (`engine_v2_draft/schema_v2.json`) + golden-file regression tests. | Schema changes require minor version bump + full test pass. | Phase 2 Draft |

---

## 3. Static UI Prototype Spec — Screens 1–7 (`ui_prototype/`)
1. **Screen 1 — Start:** Exact D3 non-diagnostic intended-use sentence, on-device D5 privacy notice, and **18+ confirmation gate**.
2. **Screen 2 — Capture Guide:** Label framing overlay, glare/focus quality hints, and *"rotate tube slowly"* multi-frame prompt.
3. **Screen 3 — What I Read:** Highlighted text regions / token spans and controlled-ingredient outlines over the simulated label panel.
4. **Screen 4 — Result:** Three non-green bands — **A (Red/Orange)**, **B (Amber)**, **C (Neutral Blue-Slate)** — zero checkmarks, coverage meter, and permanent limitation line.
5. **Screen 5 — Shelf View:** Local-only saved product cards with non-green band badges and rulepack version tags.
6. **Screen 6 — DermoCard Preview:** Print/PDF-ready 1-page clinician summary with verbatim OCR, provenance, and rulepack verification level.
7. **Screen 7 — About & Rulepack:** Engine version, rulepack verification badge, D5/D3 statements, and change log.

**Mandatory Prototype Watermark:**  
*"Interface prototype rendering real/sample engine output; not live capture — DRAFT / UNVERIFIED"*
