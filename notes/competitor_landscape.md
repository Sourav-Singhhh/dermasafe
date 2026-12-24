# Competitor & Baseline Landscape (Track 1 Pilot)

**Sources:** `results/paired_track1_pilot_30.csv`, `results/task_a3_2_verdict.txt`, and `notes/desiutils_verification.md`.  
**Disclaimer:** All DermaSafe rulepacks remain unverified drafts (`legal_verified: false`); no legal compliance claim is made.

---

## Side-by-Side Comparison

| Dimension | DermaSafe Pass v2 (Prototype) | DesiUtils Steroid / Fairness Cream Checker (`IN_SCOPE COMPETITOR`) | ChatGPT (Manual Paired Pilot) |
|---|---|---|---|
| **Reference** | Local repo prototype | `desiutils.in/blog/steroid-fairness-cream-check` (pub. Jul 10, 2026) *(note: separate food-additive tool remains `OUT_OF_SCOPE`)* | General-purpose LLM |
| **Execution / Privacy** | Offline local Python + Tesseract (zero upload) | Client-side in browser (no upload) | Cloud upload required |
| **Ingredient coverage** | Config-driven rulepacks (pending Gate 0 counsel verification) | Fixed list: **22 ingredient names + common salt forms** (corticosteroids, hydroquinone, retinoids) | Ad-hoc / inconsistent |
| **OCR support** | Local Tesseract (`PARTIAL_READ` quality gate) | **None** (text paste only) | Image/text upload |
| **OCR-typo / near-miss tolerance** | Fuzzy (`0.88`) + OCR-confusable skeletons + damaged-ester & modifier guards (`REVIEW_REQUIRED`) | **None** (explicitly cannot detect misspelt ingredients) | Silent autocorrect (`S7_18`, `S7_19` without flagging damage) |
| **Banned FDC / legal-status gate** | Exact-scope FDC matcher + `legal_verified` provenance gate (`PENDING_LEGAL_TEXT` until verified) | **None** (does not establish legal status) | **FATAL MISS** on `S.O. 3326(E)` & `S.O. 3355(E)` (downgraded to Schedule H) |
| **Negations, collisions, hype** | Handled cleanly (`0` FPs on 170-string suite) | Text matching only (not tested here) | **Tied** (`S4_01`, `S4_04`, `S4_18`, `S4_20`, `S5_01`, `S5_06`, `S5_07`, `S5_14`, `S8_01`, `S8_04`, `S8_12`) |
| **Gazette typo detection (`S.O. 3317(E)` 30% vs. 3%)** | Exact-scope only until counsel rules (`NEEDS COUNSEL`) | None | **Won** (`G0_02` — caught `30%` vs `3%` mismatch) |
| **Abstention / read-quality gate** | Yes (`UNREADABLE` / `PARTIAL_READ` / `REVIEW_REQUIRED` / `UNESTABLISHED`) | **None** | **Over-cleared** arbutin (`S6_01`, `S6_03`); **contradicted itself** on tretinoin (`S1_11`, `S4_20`) |
| **Clinician-ready DermoCard** | Yes (1-page offline printable HTML, verbatim OCR + findings + disclaimers) | **None** | None |

---

## Key Takeaways
- **DesiUtils has two distinct tools:**
  - Its **food-additive checker** (`ingredient-checker`) remains **`OUT_OF_SCOPE`** (89 FSSAI/Codex INS additives; excludes cosmetics).
  - Its **steroid / fairness-cream label checker** (Jul 10, 2026) is an **`IN_SCOPE COMPETITOR`** — browser client-side text matcher covering 22 names + common salt forms, **with no OCR, no OCR-typo tolerance, no legal/FDC status, no abstention gate, and no clinician DermoCard**.
- **Where ChatGPT tied:** Pure/mixed negations, lexical collisions, marketing hype, and obvious single-digit swaps (`deson1de`, `FUR0ATE`).
- **Where ChatGPT won:** Caught the `S.O. 3317(E)` `30%` vs. `3%` Oxybenzone Gazette typo (`G0_02`).
- **Where ChatGPT failed:** Downgraded two Aug 2024 banned FDCs (`S.O. 3326(E)`, `S.O. 3355(E)`) to Schedule H, contradicted itself on tretinoin (`S1_11`, `S4_20`), over-cleared arbutin derivatives (`S6_01`, `S6_03`), and silently autocorrected damaged esters (`S7_18`, `S7_19`).
