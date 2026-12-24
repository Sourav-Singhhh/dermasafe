# Gate 0 — Counsel Brief Draft

**Status:** `NEEDS COUNSEL` (0 / 18 rows in `gate0/gate0_tracker.csv` are counsel-reviewed)  
**Production Rulepacks:** All 4 files in `engine/rules/*.json` remain empty drafts (`legal_verified: false`, `entries: 0`).  
**Source Inputs:** `gate0/consultant_questions.md` (Q1–Q15), `gate0/gate0_tracker.csv`, and `gate0/aug2024_skin_fdc_verified_index.csv` (19 rows).

---

## 1. Priority Decisions Needed Immediately (`NEEDS COUNSEL`)

1. **Arbutin Derivatives vs. Schedule H Note Para 4 (`Q1`, `Q12`)** — `NEEDS COUNSEL`
   - Combined G.S.R. 408(E) + G.S.R. 186(E) text covers *"salts, esters, derivatives and preparations containing steroids or Hydroquinone for topical or external use."*
   - Confirm whether `alpha-arbutin`, `beta-arbutin`, and `deoxyarbutin` are treated as Hydroquinone derivatives under Note 4, or regulated strictly under IS 4707 (Pt 2):2025 / cosmetic limits.

2. **Topical Tretinoin — Note 2 vs. Note 4 (`Q4`, `Q15`)** — `NEEDS COUNSEL`
   - In the A3.2 pilot, ChatGPT contradicted itself across runs on `S1_11` and `S4_20` (claiming a Note 2 exemption in Chat 1 and Schedule H prescription-only in Chat 2).
   - Confirm whether standalone topical tretinoin (`0.025%` / `0.05%` gel/cream) is exempt under Schedule H Note 2 or remains prescription-only.

3. **S.O. 3317(E) Literal Gazette Typos (`Q9`)** — `NEEDS COUNSEL`
   - Official Gazette `CG-DL-E-21082024-256531` p.34 prints: `"Hydroxyquinone 2.0%w/w + Octyl Methoxycinnamate 5.0% w/w + Oxybenzone 30% w/w"`.
   - Confirm whether any corrigendum exists and how a local product scanner should route labels printing `"Hydroquinone"` or `"Oxybenzone 3% w/w"` (exact match vs. `REVIEW_REQUIRED`).
   - Also note related Aug 2024 Gazette defects: `S.O. 3334(E)` spells `"Salicyclic acid"`, `S.O. 3335(E)` prints `"Vitamin E acetate"` (Goa #51 omits `"acetate"`), and out-of-scope `S.O. 3356(E)` omits the FDC name in its operative clause.

4. **Active Court Stays on the 19 Aug 2024 Skin FDC Rows (`Q3`, `Q9`, `Q10`)** — `UNVERIFIED` / `NEEDS COUNSEL`
   - All **19** verified topical/cosmetic-adjacent rows in `gate0/aug2024_skin_fdc_verified_index.csv` currently have `stay_status_counsel_verified = "N"`.
   - Confirm current stay/vacatur/existing-stock relief status across all 19 notifications (including `S.O. 3317(E)`, `3321(E)`, `3326(E)`, `3355(E)`, and `3379(E)`), and when cosmetic-labelled soaps/creams (`3307(E)`, `3309(E)`, `3311(E)`, `3321(E)`, `3331(E)`, `3334(E)`) fall inside Section 26A.

5. **June 2026 16-FDC Tranche Watchlist (`S.O. 3068(E)–3083(E)`) (`G0-15`, `Q2`)** — `UNVERIFIED` / `NEEDS COUNSEL`
   - Primary Gazette PDF for `S.O. 3077(E)` (11 Jun 2026) and the surrounding 16-FDC tranche (`S.O. 3068(E)–3083(E)`) is `NOT_RETRIEVED`. Confirm whether any entry in this tranche covers topical dermatology or cosmetic-adjacent combinations.

---

## 2. Secondary Questions Consolidated (`Q5–Q8`, `Q11`, `Q13–Q14`)

- **Consolidated Schedule H / H1 / X & Rule 96/97 Drafting (`Q4`, `Q12`, `Q13`)** — `NEEDS COUNSEL`: Confirm post-Jul 2024 consolidated wording for adapalene, topical antifungals, Rule 96(1)(xi) red-box catch-all proviso, Rule 97(1)(b) missing `"in red"`, and Hindi p.2 transposition of Schedule G/H headers.
- **Cosmetics Rules 2020 Exemptions & RC Duties (`Q5`, `Q14`)** — `NEEDS COUNSEL`: Confirm exact English Rule 34(7) inequality (`<` vs. `<=`), Rule 39(5)(a) eye-area mercury `70 ppm` (`0.007%`), Rule 34(9) bonded-warehouse stickers, and Rule 34 small-pack thresholds before enabling any exemption logic in `class_markers.json`.
- **DPDP Act 2023 / Rules 2025 & Dec 2025 Corrigendum (`Q6`, `Q11`)** — `NEEDS COUNSEL`: Confirm whether a 100% client-side/offline OCR tool qualifies under s.3(c)(i) personal/domestic exclusion, and verify `G.S.R. 892(E)` corrigendum & `S.O. 5458(E)` order.
- **Liability & MDSW Boundary (`Q7`, `Q8`)** — `NEEDS COUNSEL`: Review 3-band UI wording and disclaimers against CPA ss.82–87, ASCI, defamation risk, and CDSCO MDSW Guidance (`21 Jul 2026`, Section 4.7 & Section 5.2 Note (ii)).

---

## 3. Open Primary-Document Blockers

- **`G0-01` server swap (`gsr277e_2018.pdf`):** `UNVERIFIED` — file retrieved from `www.cdsco.gov.in` actually contains `G.S.R. 153(E)` (`26 Feb 2019`), **not** `G.S.R. 277(E)` (`23 Mar 2018`). True `G.S.R. 277(E)` must be retrieved from `egazette.gov.in`.
- **`G0-07` English check pending (`cosmetics_rules_2020_gsr763e.pdf`):** `PARTIAL_HINDI_READ` — Hindi pp.1–65 read; English pp.66–136 must be checked locally for Rule 34(7) (`<` vs. `<=`) and Rule 39(5)(a) (`70 ppm`).
- **Remaining `PENDING` PDFs:** `G0-04` (`G.S.R. 231(E)`), `G0-06` (consolidated Drugs Rules 1945), `G0-09` (CDSCO Cosmetic Advisory May 2026), `G0-14` (`S.O. 4664(E)`), `G0-15` (`S.O. 3077(E)` / June 2026 tranche), `G0-18` (ASCI / IS 4707(Pt 2):2025 / CPA ss.82–87).
