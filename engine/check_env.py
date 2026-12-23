"""Local-only environment check for DermaSafe Pass v2 (Task A1).

Uses only Python standard library, pytesseract, and Pillow.
Zero network imports, zero external uploads, zero analytics.
"""

from importlib import metadata
from pathlib import Path
import shutil
import sys

FALLBACK_TESSERACT_PATH = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
TEST_TEXT = "DERMASAFE LOCAL OCR TEST 123"


def find_tesseract() -> str | None:
    """Locate the local Tesseract executable."""
    detected = shutil.which("tesseract")
    if detected:
        return detected
    if FALLBACK_TESSERACT_PATH.is_file():
        return str(FALLBACK_TESSERACT_PATH)
    return None


def list_installed_packages() -> None:
    """Print all installed distributions in the active Python environment."""
    print("\n=== Installed Packages (importlib.metadata) ===")
    dists = sorted(
        (dist.metadata["Name"], dist.version)
        for dist in metadata.distributions()
        if dist.metadata["Name"] is not None
    )
    if not dists:
        print("  (none found)")
        return
    for name, version in dists:
        print(f"  {name}=={version}")


def main() -> int:
    print("=== Python Environment ===")
    print(f"Python version: {sys.version}")
    print(f"Executable:     {sys.executable}")

    print("\n=== Library Imports ===")
    try:
        import pytesseract  # noqa: PLC0415
        print(f"pytesseract: OK ({getattr(pytesseract, '__version__', 'version unknown')})")
    except ImportError as exc:
        print(f"pytesseract: FAILED ({exc})")
        list_installed_packages()
        return 1

    try:
        from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
        import PIL  # noqa: PLC0415
        print(f"PIL/Pillow:  OK ({getattr(PIL, '__version__', 'version unknown')})")
    except ImportError as exc:
        print(f"PIL/Pillow:  FAILED ({exc})")
        list_installed_packages()
        return 1

    print("\n=== Tesseract Executable ===")
    tesseract_cmd = find_tesseract()
    if not tesseract_cmd:
        print(
            "Tesseract NOT found on PATH or at "
            f"{FALLBACK_TESSERACT_PATH}."
        )
        list_installed_packages()
        return 1

    print(f"Tesseract path: {tesseract_cmd}")
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    try:
        version = pytesseract.get_tesseract_version()
        print(f"Tesseract version: {version}")
    except Exception as exc:
        print(f"Failed to read Tesseract version: {exc}")
        list_installed_packages()
        return 1

    try:
        languages = pytesseract.get_languages(config="")
        print(f"Installed languages ({len(languages)}): {', '.join(languages)}")
    except Exception as exc:
        print(f"Failed to list Tesseract languages: {exc}")

    print("\n=== In-Memory Local OCR Test ===")
    img = Image.new("RGB", (700, 120), color="white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default(size=28)
    except TypeError:
        font = ImageFont.load_default()
    draw.text((24, 40), TEST_TEXT, fill="black", font=font)

    try:
        extracted = pytesseract.image_to_string(img, lang="eng").strip()
        print(f"Expected text:  {TEST_TEXT!r}")
        print(f"Extracted text: {extracted!r}")
    except Exception as exc:
        print(f"Local OCR test FAILED: {exc}")
        list_installed_packages()
        return 1

    list_installed_packages()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
