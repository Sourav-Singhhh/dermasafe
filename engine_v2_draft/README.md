# `engine_v2_draft` — Phase 2 Post-Round 1 Architecture Scaffolding

**Status:** **`PHASE_2_POST_ROUND_1_DRAFT`**  
**Note:** None of the files in this folder modify the frozen Phase 1 `engine/` modules or `engine/rules/*.json`. All rules remain external, config-driven JSON with zero generative LLM calls in any decision path.

---

## Planned Modules (A3–A9)

- **A3 — Capture-Quality Gate (`capture_quality.py`, planned):**
  - Computes blur variance, specular glare ratio, exposure clipping, and tilt/skew before OCR.
  - **`numpy` / `opencv` optional:** pure-Pillow fallback uses `ImageStat.Stat` + edge filter variance so offline installs remain lightweight.
  - Hard rule: never force `FULL_READ` on low-confidence frames.

- **A4 — Ingredient-Block Completeness (`block_completeness.py`, planned):**
  - Detects missing `INGREDIENTS:` / `COMPOSITION:` anchor, cropped left/right margins (e.g., `D2_18` curved-edge truncation), and abrupt line cutoffs.
  - Incomplete blocks always escalate to Band B (`[WARNING / AMBER]`).

- **A5 — Multi-Frame Fusion (`fusion.py`, planned):**
  - Accepts 2–3 overlapping rotated frames of a curved tube.
  - Uses **conservative union rules**: any non-negated Track A flag (`PROHIBITED_FDC`, `RX_SCHEDULE_H`, `PENDING_LEGAL_TEXT`, `REVIEW_REQUIRED`) detected in **any** readable frame is preserved in the fused output and DermoCard.

- **A6 — OCR-Confusion & Alias Index (`ocr_aliases_v2.json`, planned):**
  - Moves OCR digit/letter confusable tables and verified salt/ester lists into versioned external JSON.
  - Confusable/fuzzy hits route strictly to `REVIEW_REQUIRED` — never to authoritative `PROHIBITED_FDC` or `RX_SCHEDULE_H`.

- **A7 — Timing & Latency Budgets:**
  - Every evaluation populates `timings_ms` (`decode`, `preprocess`, `ocr`, `normalize`, `match`, `total`).
  - Target prototype budget (untested placeholder): `total <= 1500 ms` per single frame on commodity laptop CPU (`<= 4000 ms` for 3-frame fusion).

- **A8 — `hin` / `mar` Traineddata Plan:**
  - Install local Tesseract `hin.traineddata` and `mar.traineddata` alongside `eng` and `osd`.
  - Benchmark mixed Hindi/Marathi/English OTC labels before claiming multi-script OCR support.

- **A9 — JSON Schema v2 & Golden-File Tests:**
  - Output contract defined in `engine_v2_draft/schema_v2.json`.
  - Golden-file tests will snapshot deterministic JSON outputs for clean, negation, collision, FDC, damaged-ester, and unreadable fixtures.
