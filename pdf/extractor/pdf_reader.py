import pdfplumber
from extractor.ocr_support import extract_page_text


def extract_lines(pdf_path):
    """
    Extract text lines from a PDF, supporting both:
    - OCR text (via extract_page_text)
    - Normal PDF text with fonts & coordinates

    Returns a list of dicts like:
    {
        "page": int,
        "text": str,
        "font_size": float,
        "y_top": float,
        "y_bottom": float,
        "words": list
    }
    """
    lines = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):

            # ---------------------------------------------------------
            # 1️⃣ TRY OCR FIRST
            # ---------------------------------------------------------
            ocr_text = extract_page_text(page)

            if isinstance(ocr_text, str) and ("\n" in ocr_text):
                y = 0
                for t in ocr_text.split("\n"):
                    if t.strip():
                        lines.append({
                            "page": page_num,
                            "text": t.strip(),
                            "font_size": 10,  # default size (OCR gives no font info)
                            "y_top": y,
                            "y_bottom": y + 12,
                            "words": []
                        })
                        y += 12  # increase y for next line
                continue  # OCR succeeded → skip normal extraction

            # ---------------------------------------------------------
            # 2️⃣ NORMAL PDF TEXT PATH
            # ---------------------------------------------------------
            words = page.extract_words(
                extra_attrs=["fontname", "size", "top", "bottom", "x0", "x1"]
            )

            # -------------------------
            # GROUP WORDS INTO LINES
            # -------------------------
            line_map = {}  # {y_top → [words]}

            for w in words:
                if not w["text"].strip():
                    continue

                key = round(w["top"], 1)
                line_map.setdefault(key, []).append(w)

            # -------------------------
            # BUILD SORTED LINE OBJECTS
            # -------------------------
            for y_top, ws in sorted(line_map.items(), key=lambda kv: kv[0]):
                ws_sorted = sorted(ws, key=lambda w: w["x0"])  # left → right

                text = " ".join(w["text"] for w in ws_sorted).strip()
                if not text:
                    continue

                avg_size = sum(w["size"] for w in ws_sorted) / len(ws_sorted)
                y_bottom = max(w["bottom"] for w in ws_sorted)

                lines.append({
                    "page": page_num,
                    "text": text,
                    "font_size": avg_size,
                    "y_top": y_top,
                    "y_bottom": y_bottom,
                    "words": ws_sorted
                })

    return lines
