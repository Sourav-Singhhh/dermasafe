# Gate 0 — Unresolved Legal Questions for Counsel Review

**Status:** `PENDING COUNSEL REVIEW`  
**Workspace:** DermaSafe Pass v2 prototype  
**Note:** No Indian statutory rule or exemption threshold is marked `legal_verified: true` in `engine\rules\*.json` until primary Gazette PDFs are read and reviewed by qualified counsel.

---

1. **Arbutin Variants vs. Note 4 / IS 4707 (Pt 2):2025** (`PENDING COUNSEL REVIEW`)
   - Clarify the exact regulatory status and concentration/form limits (if any) for `alpha-arbutin`, `beta-arbutin`, and `deoxyarbutin` under Indian cosmetics standards (`IS 4707 (Pt 2):2025` / Note 4) vs. prohibited/prescription drug boundaries.

2. **Cosmetic vs. Drug FDC Bans — S.O. 3321(E) & S.O. 3077(E)** (`PENDING COUNSEL REVIEW`)
   - Confirm exact active combinations, dosage forms, and strength scopes in raw Gazette text for S.O. 3321(E) (2 Aug 2024) and S.O. 3077(E) (11 Jun 2026), and whether cosmetic-labelled products containing identical combinations fall within the Section 26A prohibition.

3. **Court Stays & Post-Notification Status (S.O. 4664(E) & Aug 2024 FDCs)** (`PENDING COUNSEL REVIEW`)
   - Verify current judicial stay / vacatur / modification status for S.O. 4664(E) (7 Sep 2018, post-2021 proceedings) and the August 2024 FDC notifications (S.O. 3317(E), 3321(E), 3326(E), 3355(E)), including any interim relief covering existing stock.

4. **Consolidated Schedule H / H1 / X Topical Scope** (`PENDING COUNSEL REVIEW`)
   - Obtain and verify the post-July 2024 consolidated Drugs Rules, 1945 schedules (H, H1, X) for topical dermatology actives, including esters/salts, adapalene, topical corticosteroids, hydroquinone, tretinoin, and topical antifungals (and any OTC exemptions).

5. **Rule 34 Small-Pack & Import Registration Certificate (RC) Exemptions** (`PENDING COUNSEL REVIEW`)
   - Confirm exact numeric pack-size thresholds and mandatory label disclosures under Rule 34 of the Cosmetics Rules, 2020 (as amended by G.S.R. 513(E) in 2025) and applicable import RC requirements before enabling any exemption logic in `class_markers.json`.

6. **Local-Only OCR vs. DPDP Act 2023, DPDP Rules 2025 & 16 Dec 2025 Corrigendum** (`PENDING COUNSEL REVIEW`)
   - Confirm compliance obligations (if any) when all OCR processing and label storage occur strictly offline/on-device with zero cloud uploads, including whether the 16 Dec 2025 corrigendum affects consent/notice/retention expectations for prototype volunteer or user images.

7. **CPA ss. 82–87 & Defamation / Product-Disparagement Wording Liability** (`PENDING COUNSEL REVIEW`)
   - Review the prototype's 3-band UI wording (`[STOP / RED]`, `[WARNING / AMBER]`, `[INFO / BLUE-SLATE]`), conflict-marker wording (`"cannot determine legality or misbranding"`), and DermoCard disclaimers against Consumer Protection Act, 2019 (ss. 82–87), ASCI guidelines, and defamation/disparagement risk.

8. **CDSCO MDSW Guidance (21 Jul 2026) Boundary** (`PENDING COUNSEL REVIEW`)
   - Confirm whether a non-diagnostic, product-level ingredient/label text checker with no clinical diagnosis, dosing, or treatment recommendation remains outside Medical Device Software (MDSW) regulation under the 21 Jul 2026 CDSCO guidance.

9. **S.O. 3317(E) Literal Gazette Typos (`"Hydroxyquinone"` and `"Oxybenzone 30% w/w"`)** (`PENDING COUNSEL REVIEW`)
   - Official Gazette `CG-DL-E-21082024-256531` p.34 prints `"Hydroxyquinone 2.0%w/w + Octyl Methoxycinnamate 5.0% w/w + Oxybenzone 30% w/w"`. Confirm how a product scanner should handle labels printing `"Hydroquinone"` or `"Oxybenzone 3% w/w"` (exact match vs. `REVIEW_REQUIRED`) and whether any corrigendum was issued.
   - Additional Gazette drafting defect spotted in same 2 Aug 2024 Gazette: S.O. 3356(E) (ophthalmic/nasal, out of skin scope) omits the drug name in its operative `"Now, therefore"` clause; S.O. 3379(E) (in-scope topical steroid/antibiotic/anesthetic) should also be included in the active-stay check.
   - Additional Aug 2024 defects: S.O. 3334(E) spells `"Salicyclic acid"`; Goa #51 omits `"acetate"` vs Gazette S.O. 3335(E) (`"Vitamin E acetate"`). Verify active-stay status for all in-scope Aug 2024 notifications listed in `gate0\aug2024_skin_fdc_verified_index.csv`.

10. **Cosmetic-Adjacent Aug 2024 Drug FDC Bans** (`PENDING COUNSEL REVIEW`)
    - Several cosmetic-adjacent drug FDC bans appear in the same August 2024 Gazette (e.g., S.O. 3307(E), 3309(E), 3311(E), 3321(E), 3331(E), 3334(E)). Clarify when these catch products marketed as cosmetics or soaps.

11. **DPDP Act s.3(c)(i) Personal/Domestic Exclusion** (`PENDING COUNSEL REVIEW`)
    - Confirm whether a brand-distributed, 100% client-side browser OCR tool with zero server uploads falls outside Data Fiduciary duties under s.3(c)(i) of the DPDP Act, 2023.

12. **Schedule H Note Para 4 Combined Scope & Rule 96(1)(xi) Catch-All Proviso** (`PENDING COUNSEL REVIEW`)
    - Combined text from G.S.R. 408(E) + G.S.R. 186(E) covers `"salts, esters, derivatives and preparations containing steroids or Hydroquinone for topical or external use"`. Confirm if any post-2019 amendments modified this and whether Rule 96(1)(xi)'s red-box catch-all proviso applies to any non-scheduled topical corticosteroids/antimicrobials.

13. **G.S.R. 408(E) Drafting Quirks (Rule 97(1)(b) & Hindi Transposition)** (`PENDING COUNSEL REVIEW`)
    - Rule 97(1)(b) omits `"in red"` for the non-NDPS Schedule H Rx symbol (unlike clauses (c)–(f)), and Hindi p.2 clauses (a)/(b) transpose Schedule G & H headers. Confirm consolidated Drugs Rules, 1945 wording for Track B label checks.

14. **Cosmetics Rules, 2020 Hindi/English Check** (`PENDING COUNSEL REVIEW`)
    - Confirm exact English wording of Rule 34(7) (`"less than 60 ml"` vs `"60 ml or less"`) and Rule 39(5)(a) (eye-area mercury `70 ppm` / `0.007%`), plus Rule 34(9) bonded-warehouse sticker legitimacy in Track B checks.

15. **Topical Tretinoin & Schedule H Note 2** (`PENDING COUNSEL REVIEW`)
    - Confirm whether standalone topical tretinoin (`0.025%` / `0.05%` gel) is exempt from Schedule H under Note 2 or remains prescription-only.




