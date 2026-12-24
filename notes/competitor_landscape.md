# Competitor & Baseline Landscape (Track 1 Pilot)

**Sources:** `results/paired_track1_pilot_30.csv`, `results/task_a3_2_verdict.txt`, and `notes/desiutils_verification.md`.  
**Disclaimer:** All DermaSafe rulepacks remain unverified drafts (`legal_verified: false`); no legal compliance claim is made.

---

## Side-by-Side Comparison

| Dimension | DermaSafe Pass v2 (Prototype) | ChatGPT (Manual Paired Pilot) | DesiUtils (`ingredient-checker`) |
|---|---|---|---|
| **Primary scope** | Indian topical skin label text (offline OCR + rulepack) | General-purpose LLM | Food additives only (89 FSSAI/Codex INS & E-numbers) — `OUT_OF_SCOPE` |
| **Cosmetics / topical drugs** | Yes (config-driven) | Ad-hoc / inconsistent | Explicitly excluded (`OUT_OF_SCOPE`) |
| **Offline / zero upload** | Yes (local Python + Tesseract) | No (cloud upload required) | N/A (`OUT_OF_SCOPE`) |
| **Negations, collisions, hype, `deson1de`, `FUR0ATE`** | Handled cleanly (`REVIEW_REQUIRED` on OCR typos) | **Tied** (`S4_01`, `S4_04`, `S4_18`, `S4_20`, `S5_01`, `S5_06`, `S5_07`, `S5_14`, `S7_11`, `S7_17`, `S8_01`, `S8_04`, `S8_12`) | `OUT_OF_SCOPE` |
| **Gazette typo detection (`S.O. 3317(E)` 30% vs. 3%)** | Exact-scope only until counsel rules (`NEEDS COUNSEL`) | **Won** (`G0_02` — caught `30%` vs `3%` mismatch) | `OUT_OF_SCOPE` |
| **Banned FDCs (`S.O. 3326(E)`, `S.O. 3355(E)`)** | Routes to draft / exact-scope gate (never downgrades silently once verified) | **FATAL MISS** (`G0_03` & `G0_04` — downgraded banned FDCs to Schedule H) | `OUT_OF_SCOPE` |
| **Topical tretinoin consistency (`S1_11`, `S4_20`)** | Deterministic (`PENDING_LEGAL_TEXT` while unverified) | **Contradicted itself** (Chat 1: Note 2 exemption; Chat 2: Schedule H Rx-only) | `OUT_OF_SCOPE` |
| **Arbutin derivatives (`S6_01`, `S6_03`)** | Conservative `REVIEW_REQUIRED` | **Over-cleared** as `"Cosmetic"` (ignored Schedule H Note 4 `"derivatives"`) | `OUT_OF_SCOPE` |
| **Truncated ester OCR (`S7_18`, `S7_19`)** | Flags `DAMAGED_ESTER` → `REVIEW_REQUIRED` | **Silent autocorrect** (`valerat`/`acetonid` → Schedule H without flagging OCR damage) | `OUT_OF_SCOPE` |

---

## Key Takeaways
- **Where ChatGPT tied:** Pure/mixed negations, lexical collisions, marketing hype, and obvious single-digit swaps (`deson1de`, `FUR0ATE`).
- **Where ChatGPT won:** Caught the `S.O. 3317(E)` `30%` vs. `3%` Oxybenzone Gazette typo (`G0_02`).
- **Where ChatGPT failed:** Downgraded two Aug 2024 banned FDCs (`S.O. 3326(E)`, `S.O. 3355(E)`) to Schedule H, contradicted itself on tretinoin (`S1_11`, `S4_20`), over-cleared arbutin derivatives (`S6_01`, `S6_03`), and silently autocorrected damaged esters (`S7_18`, `S7_19`).
- **DesiUtils:** `OUT_OF_SCOPE` (food-only INS/FSSAI tool).
