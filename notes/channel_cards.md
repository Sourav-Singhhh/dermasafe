# Channel Cards (Draft — Unvalidated Hypotheses)

**Field Validation Status:** **`UNVALIDATED_FIELD`** — no interviews, clinic pilots, or buyer conversations have been conducted yet (skipped/deferred). Do **not** cite any assumption below as validated demand.

---

## 1. Dermatology Waiting Rooms — `UNVALIDATED_FIELD`
- **User:** Patients waiting for a consult who brought OTC/online creams.
- **Problem:** Unclear whether a tube contains a prescription steroid, hydroquinone, or banned FDC before seeing the doctor.
- **Value:** 1-page printable/local DermoCard summary of printed active names prior to consultation.
- **Distribution:** QR poster in clinic waiting area.
- **Operational Feasibility:** Medium — requires clinic permission and zero clinic IT integration if client-side.
- **Cost Assumptions:** Low (`UNVERIFIED`: poster printing + offline static hosting).
- **Trust Concerns:** Clinic may worry about implied endorsement or liability for false positives/negatives.
- **Risks:** CDSCO MDSW boundary risk if perceived as clinical triage; waiting-room lighting glare.

## 2. Teledermatology Pre-Consultation — `UNVALIDATED_FIELD`
- **User:** Remote patients preparing photos before an online dermatology consult.
- **Problem:** Blurry ingredient photos force doctors to spend consult time squinting at labels.
- **Value:** Local text summary + verbatim OCR preview encouraging clearer pack photos before upload.
- **Distribution:** Optional pre-consult checklist link.
- **Operational Feasibility:** Medium — depends on platform willingness to link to an unendorsed utility.
- **Cost Assumptions:** Low (`UNVERIFIED`: browser-side runtime).
- **Trust Concerns:** Data-privacy skepticism if users assume images are sent to a third-party server.
- **Risks:** DPDP / MDSW classification review (`NEEDS COUNSEL`); integration overhead.

## 3. Pharmacy Counter Info — `UNVALIDATED_FIELD`
- **User:** Walk-in consumers asking pharmacists for fairness/acne/rash creams.
- **Problem:** Verbal confusion between cosmetic brightening creams and prescription topical steroids.
- **Value:** Neutral, color-independent printed-label check (`[STOP / RED]`, `[WARNING / AMBER]`, `[INFO / BLUE-SLATE]`).
- **Distribution:** Countertent card / optional kiosk helper.
- **Operational Feasibility:** Low–Medium — busy counter staff may skip extra steps; pharmacists may resist flagging stocked items.
- **Cost Assumptions:** Low (`UNVERIFIED`: printed tent card).
- **Trust Concerns:** Incentive conflict if the tool flags high-margin products.
- **Risks:** CPA / defamation wording liability (`NEEDS COUNSEL`); retailer pushback.

## 4. Campus Wellness — `UNVALIDATED_FIELD`
- **User:** College students buying budget skincare online or via peer recommendations.
- **Problem:** Marketing hype (`"Rx-grade"`, `"dermatologist recommended"`) obscures actual active ingredients.
- **Value:** Fast, free, privacy-preserving check teaching users to read back-of-pack INCI/composition text.
- **Distribution:** Student health clubs, hostel noticeboards, orientation leaflets.
- **Operational Feasibility:** High for small pilots; low revenue certainty.
- **Cost Assumptions:** Very low (`UNVERIFIED`: volunteer distribution).
- **Trust Concerns:** Low institutional authority without verified primary Gazette citations.
- **Risks:** Users treating `[INFO / BLUE-SLATE]` as a guarantee of skin suitability despite disclaimers.

## 5. Dermatologist / Medical Educator Creators — `UNVALIDATED_FIELD`
- **User:** Viewers following educational dermatology accounts.
- **Problem:** Comment sections repeat the same `"is this steroid cream?"` questions.
- **Value:** Neutral link/tool referencing exact primary Gazette citations (once counsel-verified).
- **Distribution:** Bio link / educational reel mention.
- **Operational Feasibility:** Medium — creators require verified legal citations and zero brand bias.
- **Cost Assumptions:** Low (`UNVERIFIED`: organic reach; creator fees unknown).
- **Trust Concerns:** Creators will not risk reputation on unverified draft rulepacks (`legal_verified: false`).
- **Risks:** Public backlash if any high-profile product is misclassified; ASCI endorsement rules (`NEEDS COUNSEL`).

## 6. Consumer Carton QR / Post-Purchase — `UNVALIDATED_FIELD`
- **User:** Consumers who already bought a cream/serum and want to verify the printed label.
- **Problem:** Tiny fonts, curved tubes, and multi-language labels make post-purchase reading hard.
- **Value:** Local-only ingredient readout with `already_prescribed` tone adjustment (without stripping findings).
- **Distribution:** Independent brand cartons or consumer-packaging insert (strictly non-promotional).
- **Operational Feasibility:** Low until brand-neutral governance (`TECH-08`) and counsel sign-off are complete.
- **Cost Assumptions:** Unknown (`UNVERIFIED`: packaging artwork change cycle).
- **Trust Concerns:** Consumers may distrust a tool linked from a brand's own carton.
- **Risks:** Brand-swap bias perception; regulatory scrutiny over product-level claims (`NEEDS COUNSEL`).
