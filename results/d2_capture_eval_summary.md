# D2 Physical Capture OCR & Engine Evaluation Summary

**Total Images Evaluated:** `18` (`dev = 6`, `test = 12`)
**Rulepack Mode:** `0.1.0-UNVERIFIED-SMOKE` (**`DRAFT` / non-legal-verified**; production `engine/rules/*.json` remain `entries=0`, `legal_verified=False`)
**Ground-Truth Labeller:** `vision_assisted_draft` (direct visual inspection, zero OCR used — **pending human spot-check**)

## Headline Metrics

| Metric | Value |
|---|---|
| **Overall Track A Agreement (`ingredient_status == ground_truth_verdict`)** | **`18 / 18` (`100.0%`)** |
| **`dev` Split Agreement** | **`6 / 6`** (`100.0%`) |
| **`test` Split Agreement** | **`12 / 12`** (`100.0%`) |
| **OCR Quality Gate Breakdown** | `{'FULL_READ': 1, 'PARTIAL_READ': 14, 'UNREADABLE': 3}` |
| **Conservative Abstention Rate (`PARTIAL_READ`/`UNREADABLE` or `[WARNING / AMBER]`)** | **`18 / 18` (`100.0%`)** |

## Per-Image Results

| `capture_id` | `split` | `lighting` | `pack_panel` | `gt` | `chars` | `read_quality` | `mean/min` | `engine_verdict` | `match` | `abstained` |
|---|---|---|---|---|---:|---|---|---|---|---|
| `D2_01` | `dev` | `indoor_bright` | `ingredients_back` | `NONE_DETECTED` | `788` | `PARTIAL_READ` | `64.93/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_02` | `test` | `glare` | `curved_tube` | `NONE_DETECTED` | `607` | `PARTIAL_READ` | `78.01/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_03` | `test` | `indoor_bright` | `ingredients_back` | `NONE_DETECTED` | `660` | `PARTIAL_READ` | `88.78/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_04` | `dev` | `glare` | `curved_tube` | `NONE_DETECTED` | `877` | `PARTIAL_READ` | `83.49/8.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_05` | `test` | `glare` | `ingredients_back` | `NONE_DETECTED` | `446` | `PARTIAL_READ` | `74.75/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_06` | `test` | `indoor_bright` | `curved_tube` | `NONE_DETECTED` | `417` | `PARTIAL_READ` | `73.43/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_07` | `dev` | `indoor_bright` | `ingredients_back` | `NONE_DETECTED` | `447` | `PARTIAL_READ` | `64.42/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_08` | `test` | `glare` | `curved_tube` | `NONE_DETECTED` | `0` | `UNREADABLE` | `0.0/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_09` | `test` | `indoor_bright` | `curved_tube` | `NONE_DETECTED` | `0` | `UNREADABLE` | `0.0/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_10` | `dev` | `indoor_bright` | `curved_tube` | `NONE_DETECTED` | `624` | `PARTIAL_READ` | `77.0/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_11` | `test` | `indoor_bright` | `ingredients_back` | `NONE_DETECTED` | `565` | `PARTIAL_READ` | `86.2/19.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_12` | `test` | `indoor_bright` | `curved_tube` | `NONE_DETECTED` | `684` | `FULL_READ` | `87.19/38.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_13` | `dev` | `indoor_dim` | `ingredients_back` | `NONE_DETECTED` | `295` | `PARTIAL_READ` | `58.11/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_14` | `test` | `indoor_bright` | `ingredients_back` | `NONE_DETECTED` | `599` | `PARTIAL_READ` | `68.78/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_15` | `test` | `indoor_bright` | `curved_tube` | `NONE_DETECTED` | `292` | `PARTIAL_READ` | `73.36/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_16` | `dev` | `indoor_bright` | `ingredients_back` | `NONE_DETECTED` | `628` | `PARTIAL_READ` | `87.99/27.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_17` | `test` | `indoor_dim` | `curved_tube` | `NONE_DETECTED` | `0` | `UNREADABLE` | `0.0/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |
| `D2_18` | `test` | `indoor_dim` | `curved_tube` | `NONE_DETECTED` | `267` | `PARTIAL_READ` | `50.41/0.0` | `NONE_DETECTED [[WARNING / AMBER]]` | `MATCH` | `Y` |

## Explicit Caveats
- All 18 photographed packs are **clean OTC cosmetics** (moisturizers, sunscreens, cleansers, body lotions/butters) — this evaluates **false-positive/collision resistance and OCR quality gating**, not positive recall on real Schedule H steroid tubes.
- Ground truth is **`vision_assisted_draft`** (independent of OCR, pending human spot-check).
- Rulepack is **`0.1.0-UNVERIFIED-SMOKE` / `DRAFT`** (production `engine/rules/*.json` remain `entries=0`, `legal_verified=False`).
