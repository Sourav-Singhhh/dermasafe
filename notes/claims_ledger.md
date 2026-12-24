# DermaSafe Pass v2 — Claims Ledger (C1–C10)

**Seeded:** Dec 24, 2026 (Master Plan v1.0 Section 8)  
**Production Rulepacks:** All 4 files in `engine/rules/*.json` remain empty drafts (`legal_verified: false`, `entries: 0`).  
**Verification State Values:** `UNVERIFIED` | `SECONDARY_ONLY` | `PRIMARY_TEXT_VERIFIED` | `UNVALIDATED_FIELD` | `NEEDS_COUNSEL` | `VERIFIED_LOCAL_TEST`

## Exact D3 Intended-Use Sentence
> *"DermaSafe Pass v2 is a non-diagnostic, product-level ingredient-label reader that summarizes printed composition text against referenced Indian regulatory texts; it does not diagnose, monitor, alert on, or recommend treatment for any skin condition or replace a qualified clinician or pharmacist."*

## Minor Plan Cleanups Noted
- **T4 confidence scope:** Default to **image-level** OCR confidence (`mean_conf` / `min_conf` / `read_quality`) unless token-level weighting takes `< 1` day.
- **D3 paired alongside D1/D2/D4:** Keep **D3** (intended-use / MDSW & wording boundary) tracked explicitly alongside D1 (rulepack verification), D2 (held-out real-pack OCR test), and D4 (DesiUtils steroid checker + repeated LLM consistency test).
- **Exact primary-text references:** Track `Rule 34(7)` (`<` vs `<=` in English `cosmetics_rules_2020_gsr763e.pdf`), `Rule 39(5)(a)` (`70 ppm` / `0.007%` eye-area mercury), and `Schedule H Note para 4` (`G.S.R. 408(E)` + `G.S.R. 186(E)` combined wording).

---

| ID | Claim | Target Slide | Evidence Needed | Verification State | Proof File | Last Checked | Fallback (if unvalidated) |
|---|---|---|---|---|---|---|---|
| `C1` | Facial topical steroid misuse and non-physician access are documented problems in India | Slide 1 | Peer-reviewed Indian dermatology studies | `SECONDARY_ONLY` | `notes/secondary_evidence_brief.md` | 2026-12-24 | Cite published study stats only; do not extrapolate nationwide prevalence |
| `C2` | Schedule H Note para 4 covers topical/external steroids and Hydroquinone | Slide 1 / 2 | Primary Gazette wording (`G.S.R. 408(E)` + `G.S.R. 186(E)`) | `PRIMARY_TEXT_VERIFIED` (`NEEDS_COUNSEL` on scope/derivatives) | `gate0/gate0_tracker.csv` (`G0-02`, `G0-05`); `gate0/primary_source_checklist.md` | 2026-12-24 | State exact printed text only; flag arbutin/tretinoin as `NEEDS_COUNSEL` |
| `C3` | Aug 2024 Gazette lists 19 topical/cosmetic-adjacent FDC prohibitions (`S.O. 3307(E)–3379(E)`) | Slide 1 / 2 | Primary Gazette PDF + counsel stay status check | `PRIMARY_TEXT_VERIFIED` (`NEEDS_COUNSEL` on court stays) | `gate0/aug2024_skin_fdc_verified_index.csv` | 2026-12-24 | State `"listed in Aug 2024 Gazette; active stay status pending counsel review"` |
| `C4` | Cosmetics Rules 2020 small-pack exemptions (`Rule 34(7)`) and mercury limit (`Rule 39(5)(a)`) | Slide 2 | English pp.66–136 check of `G.S.R. 763(E)` | `UNVERIFIED` (`PARTIAL_HINDI_READ`) | `gate0/gate0_tracker.csv` (`G0-07`) | 2026-12-24 | Omit numeric threshold claims; keep `small_pack_exemptions` empty |
| `C5` | DermaSafe Pass v2 engine passes deterministic offline safety tests (negation, collision, exact-scope FDC, OCR-typo `REVIEW_REQUIRED`, brand-swap parity) | Slide 2 | Local unit & 170-string synthetic smoke tests | `VERIFIED_LOCAL_TEST` (synthetic fixtures only) | `results/task_a3_1_final_unit_tests.txt`; `results/task_a3_summary.txt` | 2026-12-24 | Clearly label `"synthetic fixture validation only — not live statutory accuracy"` |
| `C6` | Local Tesseract OCR reliably reads real Indian pack photos | Slide 2 | D2 held-out real-pack capture test with pre-labelled ground truth | `PARTIAL_READ` baseline (`UNVERIFIED` for `FULL_READ`) | `results/real_pack_ocr_pilot.csv`; `results/ocr_preprocess_comparison.csv` | 2026-12-24 | Claim `"conservative PARTIAL_READ gating with verbatim preview"`, not autonomous clearing |
| `C7` | DermaSafe Pass v2 differs from DesiUtils steroid checker and general LLMs on legal-status gating, abstention, and OCR-typo handling | Slide 2 | D4 direct test: DesiUtils steroid checker + repeated LLM consistency runs | `UNVERIFIED` (DesiUtils steroid checker not yet run on pilot cases) | `notes/desiutils_verification.md`; `notes/competitor_landscape.md`; `results/task_a3_2_verdict.txt` | 2026-12-24 | Cite published DesiUtils limitations and ChatGPT pilot observations only |
| `C8` | Product stays strictly outside CDSCO MDSW clinical monitoring/diagnosis (`D3`) | Slide 2 / 3 | Exact D3 intended-use statement + counsel check on `CDSCO/MD/GD/MDSW/01/2026` | `PRIMARY_TEXT_VERIFIED` (`NEEDS_COUNSEL` on boundary) | `gate0/gate0_tracker.csv` (`G0-16`); `notes/skinline_protocol_checklist.md` | 2026-12-24 | Use exact non-diagnostic D3 wording; zero diagnosis/monitoring/treatment claims |
| `C9` | Clinicians/pharmacists or consumers prefer DermoCard over reading a raw tube photo | Slide 3 | Live field interviews & usability feedback | `UNVALIDATED_FIELD` | `notes/channel_cards.md`; `notes/dermocard_comparison.md` | 2026-12-24 | Explicitly mark `"Unvalidated hypothesis — field testing deferred"` |
| `C10` | Local-first offline architecture has zero external uploads / telemetry and clear sustainability trade-offs | Slide 3 | Offline-import audit, package list, honest compute/print trade-offs | `VERIFIED_LOCAL_TEST` (offline) / `UNRESOLVED WEAKNESS` (sustainability) | `results/task_a1_env_check.txt`; `notes/sustainability_and_inclusivity_analysis.md` | 2026-12-24 | Avoid `"digital = sustainable"`; state offline privacy benefit + unmeasured energy trade-offs |
