"""Local-only OCR adapter wrapping Tesseract via pytesseract and Pillow (TECH-01).

Zero network imports, zero external uploads, zero analytics.
"""

from pathlib import Path
import shutil
import time

FALLBACK_TESSERACT_PATH = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")

UNREADABLE_MEAN_CONF = 45.0
UNREADABLE_MIN_TOKENS = 2
PARTIAL_MEAN_CONF = 75.0
PARTIAL_MIN_CONF = 30.0


def find_tesseract() -> str | None:
    """Locate the local Tesseract executable."""
    detected = shutil.which("tesseract")
    if detected:
        return detected
    if FALLBACK_TESSERACT_PATH.is_file():
        return str(FALLBACK_TESSERACT_PATH)
    return None


def classify_read_quality(
    raw_text: str,
    token_count: int,
    mean_conf: float,
    min_conf: float,
    *,
    unreadable_mean_conf: float = UNREADABLE_MEAN_CONF,
    unreadable_min_tokens: int = UNREADABLE_MIN_TOKENS,
    partial_mean_conf: float = PARTIAL_MEAN_CONF,
    partial_min_conf: float = PARTIAL_MIN_CONF,
) -> str:
    """Classify OCR read quality into UNREADABLE, PARTIAL_READ, or FULL_READ."""
    if not raw_text or not raw_text.strip() or token_count < unreadable_min_tokens or mean_conf < unreadable_mean_conf:
        return "UNREADABLE"
    if mean_conf < partial_mean_conf or min_conf < partial_min_conf:
        return "PARTIAL_READ"
    return "FULL_READ"


def make_text_ocr_result(
    text: str,
    read_quality: str = "FULL_READ",
    latency_s: float = 0.0,
) -> dict:
    """Build an OCR-shaped result dictionary for direct text inputs."""
    raw = text or ""
    tokens = raw.split()
    return {
        "raw_text": raw,
        "mean_conf": 100.0 if read_quality == "FULL_READ" and tokens else 0.0,
        "min_conf": 100.0 if read_quality == "FULL_READ" and tokens else 0.0,
        "token_count": len(tokens),
        "read_quality": read_quality,
        "latency_s": round(latency_s, 6),
        "source": "text",
    }


def run_ocr_image(
    image_path: str | Path,
    lang: str = "eng",
) -> dict:
    """Run local Tesseract OCR on an image file converted to grayscale via Pillow."""
    import pytesseract  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    tesseract_cmd = find_tesseract()
    if not tesseract_cmd:
        raise FileNotFoundError(
            f"Tesseract executable not found on PATH or at {FALLBACK_TESSERACT_PATH}"
        )
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    start = time.perf_counter()
    with Image.open(image_path) as img:
        gray = img.convert("L")
        data = pytesseract.image_to_data(
            gray,
            output_type=pytesseract.Output.DICT,
            lang=lang,
        )
    latency_s = time.perf_counter() - start

    tokens: list[str] = []
    confs: list[float] = []
    texts = data.get("text", [])
    raw_confs = data.get("conf", [])

    for tok, conf in zip(texts, raw_confs):
        tok_str = (tok or "").strip()
        if not tok_str:
            continue
        try:
            conf_val = float(conf)
        except (TypeError, ValueError):
            continue
        if conf_val < 0:
            continue
        tokens.append(tok_str)
        confs.append(conf_val)

    raw_text = " ".join(tokens)
    token_count = len(tokens)
    mean_conf = (sum(confs) / token_count) if token_count else 0.0
    min_conf = min(confs) if confs else 0.0
    read_quality = classify_read_quality(raw_text, token_count, mean_conf, min_conf)

    return {
        "raw_text": raw_text,
        "mean_conf": round(mean_conf, 2),
        "min_conf": round(min_conf, 2),
        "token_count": token_count,
        "read_quality": read_quality,
        "latency_s": round(latency_s, 6),
        "source": str(image_path),
    }
