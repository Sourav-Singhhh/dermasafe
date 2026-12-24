# Secondary Evidence Brief — Topical Steroid Misuse & Irrational FDC Self-Medication (India)

**Evidence Tag Legend:** `PRIMARY SOURCE CLAIM` | `SECONDARY SOURCE CLAIM` | `UNVALIDATED_FIELD` | `NEEDS COUNSEL`

---

## 1. Purpose & Honest Boundary
- Live clinician and pharmacist interviews are **deferred** due to reach constraints (**`UNVALIDATED_FIELD`**).
- This brief aggregates peer-reviewed Indian dermatology studies and Gate 0 regulatory cross-references to establish that topical steroid misuse and irrational fixed-dose combination (FDC) self-medication are documented population-level problems.
- **Explicit limitation (`UNVALIDATED_FIELD`):** Published clinical literature validates the **problem**, **not** whether clinicians or pharmacists prefer the DermaSafe Pass v2 DermoCard UI over reading a raw tube photo.

---

## 2. Peer-Reviewed Indian Clinical Studies (`SECONDARY SOURCE CLAIM`)

1. **Multicenter IJDVL / IADVL Study (12 centers, India — Saraswat et al., 2011)** — `SECONDARY SOURCE CLAIM`
   - Screened **2,926** facial dermatoses patients; **433 (14.8%)** misused topical corticosteroids on the face.
   - Among misusers: **59.6%** used steroid combinations, **59.3%** obtained them via non-physician recommendations (**90.3%** potent/super-potent), **29%** used them as fairness/general creams, and **90.5%** suffered local adverse effects.

2. **Pimpri, Pune OPD Study (IJSR, 2020 — `n = 472`)** — `SECONDARY SOURCE CLAIM`
   - **97.6%** unaware of proper dosage; **76.69%** unaware of side effects.
   - **57%** used a clobetasol + antibiotic + antifungal combination cream.
   - **40.04%** obtained via pharmacists/cosmetic shops (**44.49%** via family/friends).

3. **Agra Tertiary Study (IJBCP, 2019 — `1,240` screened, `80` TC misusers)** — `SECONDARY SOURCE CLAIM`
   - **72.5%** misused betamethasone valerate; **76.3%** female; **43.8%** teenagers; **37.5%** advised by friends.

4. **Western UP Cross-Sectional Study (Cureus, March 2026 — `PMID: 41959968`)** — `SECONDARY SOURCE CLAIM`
   - Reconfirms ongoing topical steroid and fairness-cream abuse in facial dermatoses.
   - Calls for stricter regulation, banning irrational FDCs, and public/pharmacist education.

---

## 3. Regulatory & Repo Cross-Reference

- **G.S.R. 408(E) & G.S.R. 186(E) (`gate0/gate0_tracker.csv` — `G0-02`, `G0-05`)** — `PRIMARY SOURCE CLAIM` / `NEEDS COUNSEL`
  - Schedule H Note para 4 covers *"salts, esters, derivatives and preparations containing steroids or Hydroquinone for topical or external use."*
  - **Open legal ambiguity (`NEEDS COUNSEL`):** Whether arbutin variants (`alpha-arbutin`, `beta-arbutin`, `deoxyarbutin`) fall under Note 4 *"derivatives"*, and whether standalone topical tretinoin is exempt under Note 2.
- **Aug 2024 156-FDC Prohibition Tranche (`S.O. 3285(E)–3440(E)`)** — `PRIMARY SOURCE CLAIM` / `NEEDS COUNSEL`
  - **19** verified topical/cosmetic-adjacent rows are indexed in `gate0/aug2024_skin_fdc_verified_index.csv` (all `primary_verified = "Y"`).
  - **Open legal ambiguity (`NEEDS COUNSEL`):** Active court-stay / vacatur / existing-stock status (`stay_status_counsel_verified = "N"` for all 19 rows) and literal Gazette typos (`S.O. 3317(E)` `"Hydroxyquinone"` / `"30% w/w"` Oxybenzone).
- **June 2026 16-FDC Tranche Watchlist (`S.O. 3068(E)–3083(E)`)** — `NEEDS COUNSEL`
  - Primary PDF for `S.O. 3077(E)` (`G0-15`) and surrounding notifications is `NOT_RETRIEVED`; topical dermatology/cosmetic-adjacent scope remains unverified.

---

## 4. Brandstorm 2027 Deck Readiness Table

- **Submission window:** ~**38 days** from Dec 24, 2026 (~Jan 31, 2027).
- **Current gate:** **`MODIFY` (leaning `REJECT`)** | **Stage 7:** **`HOLD`**

| Claim | Evidence Tag | Verified Source | What It Proves | What Remains Unproven |
|---|---|---|---|---|
| Facial topical steroid misuse & FDC abuse are widespread in India | `SECONDARY SOURCE CLAIM` | Saraswat et al. 2011; IJSR 2020; IJBCP 2019; Cureus Mar 2026 (`PMID: 41959968`) | Population-level misuse, non-physician access, and adverse effects | Whether this specific tool changes buyer/user behavior |
| Schedule H Note 4 covers topical steroids & hydroquinone | `PRIMARY SOURCE CLAIM` | `gate0/gate0_tracker.csv` (`G0-02`, `G0-05`) | Primary Gazette wording for steroids/hydroquinone | Arbutin derivative scope & tretinoin Note 2 (`NEEDS COUNSEL`) |
| 19 skin/cosmetic-adjacent FDCs appear in Aug 2024 Gazette | `PRIMARY SOURCE CLAIM` | `gate0/aug2024_skin_fdc_verified_index.csv` | Exact Gazette notification text | Active court stays & cosmetic-label enforceability (`NEEDS COUNSEL`) |
| June 2026 16-FDC tranche (`S.O. 3068(E)–3083(E)`) | `NEEDS COUNSEL` | `G0-15` watchlist (PDF `NOT_RETRIEVED`) | Watchlist item only | Exact ingredients/scope/effective status |
| DesiUtils is not a cosmetics comparator | `SECONDARY SOURCE CLAIM` | `notes/desiutils_verification.md` | Food-only INS/FSSAI tool (89 additives) | N/A |
| Clinicians/pharmacists prefer DermoCard over raw pack photo | `UNVALIDATED_FIELD` | None (interviews deferred) | Nothing yet | Real-world usability, trust, and workflow fit |
| Raw local Tesseract OCR reliability on real packs | `PRIMARY SOURCE CLAIM` | `results/real_pack_ocr_pilot.csv`; `results/ocr_preprocess_comparison.csv` | 6/6 gated to `PARTIAL_READ`; `gray_upscale_2x` improved `1.03.38 PM` (`+13.75`) | `FULL_READ` viability on curved/glossy/Hindi/Marathi packs |
