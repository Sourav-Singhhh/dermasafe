# DesiUtils Scope Verification

## 1. Food Ingredient Checker (`OUT_OF_SCOPE`)
**Tag:** `VERIFIED FACT` (via prior web check; zero live calls performed from this repo)

- **URL checked:** `desiutils.in/tools/ingredient-checker`
- **Actual scope:** Food additives only — covers **89 FSSAI / Codex INS & E-number additives** plus vegetarian/non-vegetarian dot indicators.
- **Explicit exclusion:** Explicitly **excludes cosmetics** and topical skincare/drug ingredient checking.
- **Status in historical A3.2 pilot log:** Marked **`OUT_OF_SCOPE`** on all 30 rows of `results/paired_track1_pilot_30.csv` (which tested against the food-additive checker URL).

## 2. Steroid / Fairness Cream Label Checker (`IN_SCOPE COMPETITOR`)
**Tag:** `VERIFIED FACT` (citing published page; zero live calls performed from this repo)

- **URL:** `https://desiutils.in/blog/steroid-fairness-cream-check` (published **July 10, 2026**)
- **Execution model:** Runs **client-side in browser** (no upload).
- **Coverage:** Fixed list of **22 ingredient names + common salt forms** (corticosteroids, hydroquinone, retinoids).
- **Explicit self-reported limitations:**
  - Cannot detect unlisted, misspelt, hidden, or trade-name-only ingredients.
  - Does not establish legal status.
  - Not medical advice.
- **Implication:** DesiUtils's steroid/fairness-cream checker **is** an in-scope direct comparator for text-based topical steroid screening — unlike its food-additive tool. However, it lacks OCR, OCR-typo tolerance, FDC/legal-status tracking, abstention/read-quality gating, and clinician-ready DermoCard output.
