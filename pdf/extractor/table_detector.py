import pdfplumber

def extract_tables_from_pdf(pdf_path):
    """
    Extracts tables from each page and returns structured rows.
    """
    all_tables = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            for tbl in tables:
                all_tables.append({
                    "page": page_num,
                    "rows": tbl
                })
    return all_tables
