# SkinLine Offline Photo Protocol Checklist

**Status:** **`NOT TESTED`** — **no photo sessions have been conducted.**  
**Storage Rule:** Keep **all** raw human, volunteer, or physical-pack photos **outside this Git repository** (`.gitignore` excludes `raw_photos/`, `volunteer_photos/`, `dataset_a_physical/*`, `dataset_b_online/*`, and image extensions).

---

## 1. Consent & Privacy (Pre-Capture)
- [ ] Obtain explicit written/recorded consent before any volunteer pack or skin-adjacent photo session (`NEEDS COUNSEL` on DPDP Act s.3(c)(i) vs. s.9 minor `<18` rules).
- [ ] **No faces, IDs, or personal identifiers** in frame — capture product packaging label text only.
- [ ] Process strictly **offline/on-device** with zero cloud uploads, zero third-party OCR APIs, and zero analytics.
- [ ] Record retention & deletion date before deleting raw captures after testing.

## 2. Lighting & Capture Quality
- [ ] Use diffuse, indirect daylight or overhead light to minimize specular glare on glossy tubes/foils.
- [ ] Hold camera perpendicular to the composition panel; capture curved tubes in 2–3 overlapping flat angles if needed.
- [ ] Capture the full front **and** back panels (ingredients, dosage form, strength, licence number, `"use before"` / `"date of expiry"`, warning boxes).
- [ ] Check legibility visually before leaving the session; log `read_quality` expectations (`FULL_READ` / `PARTIAL_READ` / `UNREADABLE`).

## 3. Regulatory Boundary (`CDSCO/MD/GD/MDSW/01/2026`)
- **Monitoring-risk boundary (`NEEDS COUNSEL`):** Under CDSCO MDSW Guidance (`21 Jul 2026`), Section 4.7 covers intended use in labelling/promotional material and **Section 5.2 Note (ii)** bars screening, diagnosis, monitoring, alerting, or management from General Wellness.
- Do **not** collect skin-lesion progression photos, symptom tracking logs, or treatment-response claims inside this product-label prototype.
