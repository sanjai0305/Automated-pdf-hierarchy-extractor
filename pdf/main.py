# main.py
import json
import sys
from pathlib import Path

# ---- Import your modules ----
from extractor.pdf_reader import extract_lines
from extractor.block_builder import group_lines_into_blocks
from extractor.heading_detector import compute_font_stats, is_heading, assign_heading_levels
from extractor.hierarchy_builder import build_hierarchy
from extractor.table_detector import extract_tables_from_pdf
from extractor.ai_support import ai_summarize


# ---------------------------------------------------------
# PROCESS PDF → COMPLETE PIPELINE
# ---------------------------------------------------------
def process_pdf(pdf_path: str) -> dict:
    # 1. Extract lines (OCR-aware)
    lines = extract_lines(pdf_path)

    # 2. Group lines into paragraph blocks
    blocks = group_lines_into_blocks(lines)

    # 3. Compute font statistics for rule-based fallback
    font_stats = compute_font_stats(blocks)

    # 4. Mark headings (AI first, fallback to rules)
    for block in blocks:
        block["is_heading"] = is_heading(block, font_stats)

    # 5. Assign heading levels (rule or AI result)
    assign_heading_levels(blocks)

    # 6. Build nested hierarchy
    sections = build_hierarchy(blocks)

    # 7. Extract tables
    tables = extract_tables_from_pdf(pdf_path)

    # 8. Count pages
    num_pages = max(b["page_end"] for b in blocks)

    # -----------------------------------------------------
    # 9. Add AI Summaries for each section
    # -----------------------------------------------------
    def add_summaries(section):
        """
        Use Gemini to summarize each section's content.
        """
        text_content = ""

        # Collect paragraph text
        for blk in section.get("blocks", []):
            text_content += blk["text"] + "\n"

        # Add summary if content is meaningful
        if len(text_content.strip()) > 30:
            section["summary"] = ai_summarize(text_content)
        else:
            section["summary"] = ""

        # Recursively summarize subsections
        for sub in section.get("subsections", []):
            add_summaries(sub)

    # Apply summaries to all top-level sections
    for section in sections:
        add_summaries(section)

    # -----------------------------------------------------
    # 10. FINAL JSON RESPONSE
    # -----------------------------------------------------
    result = {
        "file_name": pdf_path,
        "num_pages": num_pages,
        "sections": sections,
        "tables": tables,
    }

    return result


# ---------------------------------------------------------
# CLI SUPPORT
# ---------------------------------------------------------
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <pdf_path>")
        sys.exit(1)

    pdf_path = sys.argv[1]

    output = process_pdf(pdf_path)

    print(json.dumps(output, indent=2, ensure_ascii=False))
