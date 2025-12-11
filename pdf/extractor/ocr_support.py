
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

from PIL import Image
import pdfplumber
import io

def extract_text_with_ocr(page):
    """
    Converts a PDF page to an image and extracts text using Tesseract OCR.
    """
    pil_image = page.to_image(resolution=300).original
    text = pytesseract.image_to_string(pil_image)
    return text


def extract_page_text(page):
    """
    Extract text normally; fallback to OCR if page appears scanned.
    """
    text = page.extract_text()

    # If no text found → likely scanned → use OCR
    if text is None or text.strip() == "":
        print("[OCR] Page required OCR processing...")
        return extract_text_with_ocr(page)

    return text
