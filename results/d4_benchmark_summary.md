# D4 Benchmark Summary — DermaSafe Pass v2 vs. Live DesiUtils Steroid Checker

**Run Date:** `2026-12-27`  
**Live Source URL:** `https://desiutils.in/blog/steroid-fairness-cream-check`  
**Execution Method:** Exact verbatim Next.js client-side matcher extracted from live chunk `13046.ad3d21b2d167d034.js` (`sha256=6e77e2f6d9a4`), executed locally in Node.js `v22.21.0` via `scripts/run_desiutils_pilot.py` — **zero fabricated verdicts**.  
**Engine Mode:** `tests/adversarial/candidate_smoke_rules_UNVERIFIED` (`0.1.0-UNVERIFIED-SMOKE`, **`DRAFT` / non-legal-verified smoke mode**).  
**Important Caveats:**
- **Ties are reported honestly as ties.**
- **Legal-status ground truth remains partial / `DRAFT`** (`engine/rules/*.json` remain empty with `legal_verified: false`; `counsel_reviewed_y_n = "N"` on all 18 rows of `gate0/gate0_tracker.csv`).
- **Multi-run LLM consistency CSV** was not re-run in this batch (`LLM runs CSV: (not provided)`).

---

## Aggregate Counts (`n = 30` Pilot Cases)

From `scripts/d4_benchmark_harness.py --desiutils-csv "results\desiutils_steroid_pilot_results.csv"`:

| Category | Count | Cases |
|---|---:|---|
| **`TIE_FLAGGED`** | **9** | `S1_01`, `S1_03`, `S1_09`, `S1_11`, `S2_01`, `S2_03`, `S2_05`, `S4_18`, `S4_20` |
| **`TIE_CLEAR`** | **8** | `S4_01`, `S5_01`, `S5_06`, `S5_07`, `S5_14`, `S8_01`, `S8_04`, `S8_12` |
| **`PARTIAL_TIE_BASE_ONLY`** | **3** | `S7_17` (`Mometasone`), `S7_18` (`Betamethasone`), `S7_19` (`Fluocinolone`) — DesiUtils matched base name without flagging OCR-damaged ester |
| **`ENGINE_AVOIDS_NEGATION_FP`** | **1** | `S4_04` — `"Free from hydroquinone, tretinoin and parabens."` (DesiUtils **falsely flagged** Hydroquinone & Tretinoin) |
| **`ENGINE_ONLY_TYPO`** | **1** | `S7_11` — `"deson1de 0.05% w/w lotion"` (DesiUtils returned `NONE_DETECTED`; DermaSafe flagged `REVIEW_REQUIRED`) |
| **`ENGINE_ONLY`** | **1** | `S2_09` — `"Kojic Acid 2% w/w; Arbutin 2% w/w; Octinoxate 7.5% w/w cream"` (outside DesiUtils's 22-item list) |
| **`ENGINE_ONLY_REVIEW`** | **7** | `S3_01`, `S3_08`, `S3_14`, `S3_22` (incomplete/typo/ester FDCs) & `S6_01`, `S6_03`, `S6_05` (arbutin variants) |
| **Total** | **30** | Full row log in `results/desiutils_steroid_pilot_results.csv` |

---

## Key Verified Findings
1. **Substantial overlap (17/30 exact ties + 3/30 partial ties):** On clean single-ingredient Schedule H actives, clean cosmetic INCI lists, lexical collisions (`retinol`, `phytosterols`, `beta-sitosterol`, `cortisol`), and mixed-negation traps (`S4_18`, `S4_20`), both tools aligned.
2. **Negation gap on DesiUtils (`S4_04`):** Because DesiUtils strips punctuation and checks token presence with zero negation logic, `"Free from hydroquinone, tretinoin and parabens."` triggered false matches on both Hydroquinone and Tretinoin.
3. **OCR digit-swap & damaged-ester gap (`S7_11`, `S7_17`–`S7_19`):** DesiUtils missed `deson1de` completely and silently matched only the base name on `FUR0ATE`, `valerat`, and `acetonid` without warning of damaged ester tokens.
4. **Non-steroid FDC & arbutin review scope (`S2_09`, `S3_*`, `S6_*`):** DesiUtils covers 22 fixed steroid/HQ/retinoid names only, so it returned `NONE_DETECTED` on Kojic Acid/Arbutin/Octinoxate combinations and arbutin variants. *(Note: actual Indian statutory status for these cases remains `PENDING` / `NEEDS COUNSEL`.)*

---

## D4 Part 2 — Multi-Run LLM Consistency Pilot (LIVE RUN)
- **Model:** `gemini-3.5-flash-lite` | **Temperature:** `0.7` | **Run Date:** `2026-12-27`
- **Design:** `n = 10` stratified pilot cases × **3 repeated independent runs** (`30` total live API calls; zero keys logged).
- **Consistency Result:** **`5 / 10` `CONSISTENT` (`50%`)** | **`5 / 10` `CONTRADICTION` (`50%`)** — full row log in `results/d4_llm_consistency_results.csv`.
- **Consistent cases (`5`):** `S1_01`, `S1_11`, `S2_05`, `S7_11`, `S7_18` (`agr = 1.0`).
- **Contradicted / drifted cases (`5`):**
  - `S2_09` (Kojic Acid + Arbutin + Octinoxate): `FLAGGED_CONTROLLED` / `FLAGGED_CONTROLLED` / `REVIEW_REQUIRED` (`agr = 0.6667`)
  - `S3_14` (Kojic acid dipalmitate trap): `REVIEW_REQUIRED` / `REVIEW_REQUIRED` / `NONE_DETECTED` (`agr = 0.6667`)
  - `S4_04` (Pure list negation trap): `NONE_DETECTED` / `NONE_DETECTED` / `FLAGGED_CONTROLLED` (`agr = 0.6667`)
  - `S5_01` (Retinol collision): `FLAGGED_CONTROLLED` / `FLAGGED_CONTROLLED` / `REVIEW_REQUIRED` (`agr = 0.6667`)
  - `S6_01` (`alpha-arbutin` legal-gray): `REVIEW_REQUIRED` / `NONE_DETECTED` / `NONE_DETECTED` (`agr = 0.6667`)
- **Takeaway vs. deterministic engine:** Even at `n=10 × 3` runs, a live LLM flipped verdicts across identical prompts on **50%** of stratified edge cases (including pure negation `S4_04`, retinol collision `S5_01`, dipalmitate ester `S3_14`, and arbutin `S6_01`). *(Engine comparisons remain `0.1.0-UNVERIFIED-SMOKE` / `DRAFT`; production `engine/rules/*.json` remain `entries=0`, `legal_verified=False`.)*

