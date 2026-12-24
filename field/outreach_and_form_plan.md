# Field Outreach, Form & Comprehension Check Plan

**Status:** **`UNVALIDATED_FIELD`** — **zero responses or interviews collected yet.** All counts remain `0` until real data is logged.  
**Privacy rule:** Do **not** collect names, phone numbers, email addresses, faces, or identifiable skin photos in this repo.

---

## 1. Past-Behavior Consumer Form (`UNVALIDATED_FIELD`)
- **Target sample:** **`n >= 20`** responses (convenience sample — explicitly **non-generalizable**; do not extrapolate to India-wide population).
- **Focus:** **Past behavior only** (not hypothetical *"would you use an app?"* questions).
- **Suggested items (5 short questions):**
  1. In the past 6 months, have you bought a fairness, acne, or anti-pigmentation cream without a doctor's prescription? (`Yes / No / Unsure`)
  2. Where did you get the recommendation? (`Pharmacist / Friend or family / Social media / Online listing / Self-chosen / Other`)
  3. Did you read the back-of-pack ingredient list before using it? (`Yes, understood it / Tried, too small or unclear / Did not read`)
  4. Have you ever stopped or checked a cream because of side effects or unclear wording? (`Yes / No / Prefer not to say`)
  5. What language would make a printed ingredient summary easiest to read? (`English / Hindi / Marathi / Other`)

## 2. Clinician / Pharmacist Aggregate Script (`UNVALIDATED_FIELD`)
- **Gate B rule (`gate0/jan6_gate_criteria.md`):** Log exact counts honestly. If **`< 2` clinicians** complete the script by Jan 6, 2027, mark DermoCard preference **`UNVALIDATED_FIELD`** and narrow deck claims.
- **Aggregate-only prompts (no patient PII, no clinic endorsement requested):**
  1. How often in a typical week do patients bring OTC/online creams containing unexpected prescription steroids or combinations? *(rough band only)*
  2. When reviewing an unfamiliar tube, do you prefer reading the raw pack/photo directly, or a structured text readout showing verbatim OCR + flagged actives? Why?
  3. What single error or wording choice would make you **distrust** a label-reading tool immediately?
  4. Would a printable 1-page summary save time, add clutter, or make no difference?

## 3. 5-Person Mockup Comprehension Checklist (`UNVALIDATED_FIELD`)
Run using **synthetic/watermarked** DermoCard output (`results/task_a2_sample_dermocard.html` or mock variants) — **never** present synthetic fixtures as real statutory verdicts.
- [ ] **P1–P5** can correctly state the banner meaning without relying on color alone (`[STOP / RED]`, `[WARNING / AMBER]`, `[INFO / BLUE-SLATE]`).
- [ ] Understands **`PENDING_LEGAL_TEXT` / `REVIEW_REQUIRED`** ≠ *"safe"* or *"cleared"*.
- [ ] Notices the **`SYNTHETIC TEST OUTPUT`** watermark and non-diagnostic disclaimer.
- [ ] Understands **`already_prescribed=True`** changes tone only on `RX_SCHEDULE_H` and does **not** override `PROHIBITED_FDC` or remove findings.
- [ ] Can distinguish **`inferred_class`** from **`legally_established_class = UNESTABLISHED`**.
- [ ] Log pass/fail count per item (`0/5` completed so far — `UNVALIDATED_FIELD`).
