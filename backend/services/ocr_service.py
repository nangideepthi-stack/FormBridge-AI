from pathlib import Path

import pytesseract
from PIL import Image
from PyPDF2 import PdfReader
from pdf2image import convert_from_path

from config import get_settings


settings = get_settings()
if settings.tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd


def extract_text(file_path: str) -> tuple[str, str]:
    path = Path(file_path)
    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            reader = PdfReader(str(path))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            if text.strip():
                return text.strip(), "pdf-text"
            images = convert_from_path(str(path), dpi=200)
            text = "\n".join(pytesseract.image_to_string(image) for image in images)
            if not text.strip():
                raise RuntimeError("No readable text was found in the scanned PDF.")
            return text.strip(), "ocr"
        if suffix in {".jpg", ".jpeg", ".png"}:
            return _ocr_with_tesseract(path), "ocr"
        raise ValueError("Unsupported file type")
    except Exception as exc:
        raise RuntimeError(f"OCR unavailable: {exc}") from exc


def _ocr_with_tesseract(path: Path) -> str:
    with Image.open(path) as image:
        text = pytesseract.image_to_string(image)
    if not text.strip():
        raise RuntimeError(
            "No readable text was found. Ensure the image is clear and Tesseract OCR is installed."
        )
    return text.strip()
