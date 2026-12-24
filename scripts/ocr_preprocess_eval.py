"""Standalone OCR preprocessing comparison script (Pillow + pytesseract + stdlib only).

Does NOT modify engine/, tests/, requirements.txt, or engine/rules/*.json.
Does NOT save any processed image copies to disk (all preprocessing in memory).
"""

import csv
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageStat  # noqa: E402
import pytesseract  # noqa: E402

from engine.ocr_adapter import classify_read_quality, find_tesseract  # noqa: E402

IMG_DIR = ROOT / "dataset_a_physical"
OUT_CSV = ROOT / "results" / "ocr_preprocess_comparison.csv"

CHECK_TERMS = {
    "WhatsApp Image 2026-12-24 at 1.03.38 PM.jpeg": ["alcohol denat", "3.6", "myristyl"],
    "WhatsApp Image 2026-12-24 at 1.03.39 PM (1).jpeg": ["ingredients", "dm water", "disodium edta", "cholesterol"],
    "WhatsApp Image 2026-12-24 at 1.03.39 PM (2).jpeg": ["himalaya", "ingredients", "aqua", "tocopheryl"],
    "WhatsApp Image 2026-12-24 at 1.03.39 PM.jpeg": ["ingredients", "ethylhexyl", "methoxycinnamate", "niacinamide"],
    "WhatsApp Image 2026-12-24 at 1.03.40 PM (1).jpeg": ["ingredients", "aqua", "eucerit", "decyl oleate", "octyldodecanol"],
    "WhatsApp Image 2026-12-24 at 1.03.40 PM.jpeg": ["4.8", "isopropyl", "cetearyl", "ingredients"],
}


def _check_libs() -> None:
    print("=== Available Local Image Libraries ===")
    for mod in ("PIL", "cv2", "numpy", "skimage"):
        try:
            m = __import__(mod)
            print(f"  {mod}: AVAILABLE ({getattr(m, '__version__', 'unknown')})")
        except ImportError:
            print(f"  {mod}: NOT INSTALLED")


def _pillow_adaptive_threshold(gray: Image.Image, radius: int = 18, offset: int = 12) -> Image.Image:
    """Pure-Pillow local adaptive threshold (gray vs local box-blur mean)."""
    local_mean = gray.filter(ImageFilter.BoxBlur(radius))
    # Compute pixel difference: gray - local_mean + 128
    diff = ImageChops.subtract(gray, local_mean, scale=1.0, offset=128)
    # Threshold around 128 - offset
    thresh = 128 - offset
    return diff.point(lambda p: 255 if p >= thresh else 0, mode="L")


def _run_tesseract_data(img: Image.Image, config: str = "") -> dict:
    t0 = time.perf_counter()
    data = pytesseract.image_to_data(
        img,
        output_type=pytesseract.Output.DICT,
        lang="eng",
        config=config,
    )
    latency_s = time.perf_counter() - t0

    tokens: list[str] = []
    confs: list[float] = []
    for tok, conf in zip(data.get("text", []), data.get("conf", [])):
        tok_s = (tok or "").strip()
        if not tok_s:
            continue
        try:
            c = float(conf)
        except (TypeError, ValueError):
            continue
        if c < 0:
            continue
        tokens.append(tok_s)
        confs.append(c)

    raw_text = " ".join(tokens)
    token_count = len(tokens)
    mean_conf = (sum(confs) / token_count) if token_count else 0.0
    min_conf = min(confs) if confs else 0.0
    quality = classify_read_quality(raw_text, token_count, mean_conf, min_conf)
    return {
        "raw_text": raw_text,
        "char_count": len(raw_text),
        "token_count": token_count,
        "mean_conf": round(mean_conf, 2),
        "min_conf": round(min_conf, 2),
        "read_quality": quality,
        "latency_s": round(latency_s, 4),
    }


def _prep_baseline(im: Image.Image) -> tuple[Image.Image, str]:
    return im.convert("L"), ""


def _prep_gray_upscale_2x(im: Image.Image) -> tuple[Image.Image, str]:
    g = im.convert("L")
    w, h = g.size
    up = g.resize((w * 2, h * 2), Image.Resampling.BICUBIC)
    sharp = up.filter(ImageFilter.UnsharpMask(radius=1.5, percent=130, threshold=3))
    return sharp, ""


def _prep_clahe_adaptive(im: Image.Image) -> tuple[Image.Image, str]:
    # Pure-Pillow equivalent: grayscale -> 2x upscale -> autocontrast -> adaptive threshold.
    g = im.convert("L")
    mean_lum = ImageStat.Stat(g).mean[0]
    if mean_lum < 110:
        g = ImageOps.invert(g)
    w, h = g.size
    up = g.resize((w * 2, h * 2), Image.Resampling.BICUBIC)
    ac = ImageOps.autocontrast(up, cutoff=1)
    ad = _pillow_adaptive_threshold(ac, radius=20, offset=10)
    return ad, ""


def _prep_logo_safe_invert_check(im: Image.Image) -> tuple[Image.Image, str]:
    g = im.convert("L")
    mean_lum = ImageStat.Stat(g).mean[0]
    if mean_lum < 110:
        g = ImageOps.invert(g)
    w, h = g.size
    up = g.resize((w * 2, h * 2), Image.Resampling.BICUBIC)
    ac = ImageOps.autocontrast(up, cutoff=1)
    sharp = ac.filter(ImageFilter.UnsharpMask(radius=1.2, percent=110, threshold=3))
    return sharp, "--psm 6"


PIPELINES = [
    ("baseline", _prep_baseline),
    ("gray_upscale_2x", _prep_gray_upscale_2x),
    ("clahe_adaptive", _prep_clahe_adaptive),
    ("logo_safe_invert_check", _prep_logo_safe_invert_check),
]


def _term_hits(raw_text: str, terms: list[str]) -> tuple[list[str], list[str]]:
    low = raw_text.lower()
    hit = [t for t in terms if t in low]
    miss = [t for t in terms if t not in low]
    return hit, miss


def main() -> int:
    _check_libs()
    tess = find_tesseract()
    if not tess:
        raise FileNotFoundError("Tesseract executable not found.")
    pytesseract.pytesseract.tesseract_cmd = tess

    files = sorted(
        p for p in IMG_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
    )
    print(f"\n=== Evaluating 4 pipelines on {len(files)} images (in-memory only) ===")

    rows: list[dict] = []
    best_by_file: dict[str, dict] = {}
    base_by_file: dict[str, dict] = {}

    for p in files:
        terms = CHECK_TERMS.get(p.name, [])
        with Image.open(p) as im:
            mean_lum = round(ImageStat.Stat(im.convert("L")).mean[0], 1)
            print(f"\n--- {p.name} (mean_lum={mean_lum}, inverted_when_<110={mean_lum < 110}) ---")
            best_row = None
            for pname, fn in PIPELINES:
                proc_img, cfg = fn(im)
                res = _run_tesseract_data(proc_img, config=cfg)
                hits, misses = _term_hits(res["raw_text"], terms)
                note = f"hits={hits} misses={misses}"
                row = {
                    "file_name": p.name,
                    "pipeline": pname,
                    "mean_conf": res["mean_conf"],
                    "min_conf": res["min_conf"],
                    "char_count": res["char_count"],
                    "read_quality": res["read_quality"],
                    "latency_s": res["latency_s"],
                    "sample_fixes_or_regressions": note,
                }
                rows.append(row)
                print(
                    f"  {pname:<24} mean={res['mean_conf']:6.2f} min={res['min_conf']:5.2f} "
                    f"chars={res['char_count']:4d} quality={res['read_quality']:<12} "
                    f"lat={res['latency_s']:.3f}s | {note}"
                )
                print(f"    preview: {res['raw_text'][:150]!r}")
                if pname == "baseline":
                    base_by_file[p.name] = row
                if best_row is None or (row["mean_conf"], row["min_conf"]) > (best_row["mean_conf"], best_row["min_conf"]):
                    best_row = row
            best_by_file[p.name] = best_row

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "file_name",
                "pipeline",
                "mean_conf",
                "min_conf",
                "char_count",
                "read_quality",
                "latency_s",
                "sample_fixes_or_regressions",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n=== Wrote {len(rows)} rows -> {OUT_CSV} ===")
    print("\n=== Per-Image Best Pipeline vs Baseline ===")
    for fname, best in best_by_file.items():
        base = base_by_file[fname]
        delta = round(best["mean_conf"] - base["mean_conf"], 2)
        print(
            f"  {fname}: best={best['pipeline']} "
            f"(mean {base['mean_conf']} -> {best['mean_conf']}, delta={delta:+.2f}, "
            f"min {base['min_conf']} -> {best['min_conf']}, "
            f"quality {base['read_quality']} -> {best['read_quality']})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
