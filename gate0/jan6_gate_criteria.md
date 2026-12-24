# Gate B Criteria — January 6, 2027 (Pre-Committed Before Results)

**Commitment rule:** These criteria are locked **before** running held-out D2/D4 tests or field interviews. **Do NOT move the goalposts or extend the gate if a criterion misses.**

---

## Pre-Committed Checklist (Jan 6, 2027)

1. **Team Confirmed for 3-Person Video (WS-A)**
   - **Pass condition:** All 3 team members confirmed (**Sourav Singh, Aditi, Sanyam**) with speaking roles assigned for the 3-minute `mp4` team video (`Team of 3`, everyone speaks).
   - **Current state:** Names confirmed; exact speaking/script assignments pending (`notes/team_status.md`).

2. **Claim-Bearing Benchmark Rules Primary-Verified (D1 Subset)**
   - **Pass condition:** Every rule cited in the 3-slide deck and benchmark subset has primary Gazette text checked locally (incl. resolving `G0-01` true `G.S.R. 277(E)` and `G0-07` English `Rule 34(7)` / `39(5)(a)`), and any unverified or stayed item is explicitly excluded from authoritative claims.
   - **Fallback if missed:** Keep `engine/rules/*.json` unverified / narrow deck claims strictly to already-verified primary text (`G0-02`, `G0-05`, `G0-08`, `G0-10`–`G0-13`, `G0-16`).

3. **Held-Out D2 Capture Test Completed (Pre-Labelled Ground Truth)**
   - **Pass condition:** Ground-truth ingredient transcriptions are recorded **before** running local OCR on held-out real packs, using locked image-level confidence gating (`mean_conf` / `min_conf` / `read_quality`) — T4 stays image-level unless token-level weighting takes `< 1` day.
   - **Fallback if missed:** Report honest pilot findings from `results/real_pack_ocr_pilot.csv` (6/6 `PARTIAL_READ`) and frame OCR as assisted label reading with mandatory human verification.

4. **D4 Competitor & LLM Consistency Runs Completed**
   - **Pass condition:** Verified benchmark cases run against (a) **DesiUtils steroid / fairness-cream label checker** (`https://desiutils.in/blog/steroid-fairness-cream-check`) and (b) **repeated LLM consistency runs** (same prompt, multiple independent chats) to measure contradiction/abstention rates.
   - **Fallback if missed:** Report only published DesiUtils self-reported limitations and already-logged A3.2 ChatGPT pilot observations.

5. **Clinician / Pharmacist & Consumer Counts Logged Honestly**
   - **Pass condition:** Exact counts of completed clinician, pharmacist, and consumer checks are logged with zero fabrication.
   - **Hard rule:** If **`< 2` clinicians** are interviewed, mark **DermoCard preference as `UNVALIDATED_FIELD`** and narrow deck claims accordingly — **do NOT extend the Jan 6 gate**.
