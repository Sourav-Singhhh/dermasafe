# Sustainability & Inclusivity Analysis

**Assessment Summary:**
- **Sustainability:** **`UNRESOLVED WEAKNESS`**
- **Inclusivity:** **`UNVALIDATED`**

---

## 1. Sustainability — `UNRESOLVED WEAKNESS`
Do **not** claim *"digital = sustainable."* Real trade-offs remain unmeasured (`NOT TESTED`):
- **Device compute & battery:** Local Tesseract OCR uses CPU/memory on every scan; low-end phones may experience higher energy draw per retry if glare forces repeated captures.
- **Hosting & distribution:** Even a static offline bundle has build/CDN/transfer energy overhead when updated for Gazette rulepack revisions.
- **Printing:** Offering a "1-page printable DermoCard" introduces paper/ink consumption if clinics or pharmacies print copies per visitor.
- **E-waste:** Requiring newer cameras/smartphones for reliable curved-tube OCR indirectly favors newer hardware.
- **Metrics still needed (`NOT TESTED`):** Energy/scan on target low-end Android hardware, retry rate per usable read, bundle size & rulepack update frequency, and actual print vs. screen-only usage.

## 2. Inclusivity — `UNVALIDATED`
- **Language gap (`VERIFIED FACT`):** Local Tesseract currently has **only `eng` and `osd`** traineddata installed. **Hindi (`hin`) and Marathi (`mar`) are pending** — mixed-script labels cannot be reliably OCR'd yet.
- **Literacy & comprehension (`UNVALIDATED`):** Dense regulatory terms (`"legally_established_class"`, `"PROHIBITED_FDC"`, `"PENDING_LEGAL_TEXT"`) require plain-language testing with non-technical readers.
- **Physical pack & lighting barriers (`NOT TESTED`):** Curved tubes, glossy lamination, small print, and low lighting increase `PARTIAL_READ` / `UNREADABLE` rates, disproportionately affecting older users or users with lower-cost phone cameras.
- **Color-vision accessibility:** Banners use color-independent text prefixes (`[STOP / RED]`, `[WARNING / AMBER]`, `[INFO / BLUE-SLATE]`), but real screen-reader/contrast testing is **`NOT TESTED`**.
- **Regulatory boundary (`NEEDS COUNSEL`):** CDSCO MDSW Guidance (`21 Jul 2026`, `CDSCO/MD/GD/MDSW/01/2026`) restricts clinical monitoring/alerting/decision-support framing — plain-language wording must stay strictly product-level and non-diagnostic.
