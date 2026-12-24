# DermoCard Comparison Note (Sample HTML vs. Raw Label Text)

**Artifact compared:** `results/task_a2_sample_dermocard.html` (generated from synthetic fixture `tests/mock_rules_SYNTHETIC_ONLY`) vs. 3 representative pilot cases from `results/paired_track1_pilot_30.csv`.  
**Status:** `NOT TESTED` on physical photos (all comparisons below are text-level structural reviews only).

---

## Baseline Sample (`results/task_a2_sample_dermocard.html`)
- Self-contained offline HTML (inline CSS only, zero external fonts/URLs/scripts/ads/brand recommendations).
- Always displays: UTC timestamp, `rulepack_version`, `legal_verified_count`, `read_quality`, verbatim raw text, Track A table, separate `inferred_class` vs. `legally_established_class = "UNESTABLISHED"`, `provenance_status`, and color-independent banner label.

## 3 Representative Pilot Cases vs. Raw Label Text

| Case ID | Raw Label Text | Current Smoke Engine Output | What DermoCard Adds vs. Raw Label | Known Gap / Caveat |
|---|---|---|---|---|
| **`S1_01`** | `Betamethasone Valerate 0.1% w/w cream` | `PENDING_LEGAL_TEXT` / `[WARNING / AMBER]` | Separates verbatim text from rule status, flags unverified rulepack (`legal_verified: false`), avoids diagnosing or recommending alternatives. | Legal status remains `PENDING` until `G0-01` & counsel review complete. |
| **`S4_18`** | `paraben-free, betamethasone valerate 0.1% w/w cream` | `PENDING_LEGAL_TEXT` / `[WARNING / AMBER]` | Catches the mixed-negation trap: `"paraben-free"` does **not** suppress `"betamethasone valerate 0.1% w/w"`, showing exact clause evidence in Track A table. | Raw label emphasizes `"paraben-free"` claim; user must still confirm strength/salt visually against physical pack. |
| **`S8_01`** | `Aqua, Glycerin, Niacinamide, Ceramide NP, Phenoxyethanol. For external cosmetic use only. Cosmetic lic.` | `NONE_DETECTED` / `[WARNING / AMBER]` | Keeps `legally_established_class = "UNESTABLISHED"` and warns rather than clearing the product blindly. | **Current smoke fixtures output `[WARNING / AMBER]` on `S8_01`** due to placeholder Track B markers and `small_pack_exemptions: {"legal_verified": false}` (expected until Rule 34 thresholds are counsel-verified). |
