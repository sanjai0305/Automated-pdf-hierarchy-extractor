import streamlit as st
import json
import tempfile
import os

from extractor.pdf_reader import extract_lines
from extractor.block_builder import group_lines_into_blocks
from extractor.heading_detector import (
    compute_font_stats,
    is_heading,
    assign_heading_levels
)
from extractor.hierarchy_builder import build_hierarchy
from extractor.table_detector import extract_tables_from_pdf
from extractor.ai_support import ai_summarize


def process_pdf(pdf_path):
    lines = extract_lines(pdf_path)
    blocks = group_lines_into_blocks(lines)
    font_stats = compute_font_stats(blocks)

    for block in blocks:
        block["is_heading"] = is_heading(block, font_stats)

    assign_heading_levels(blocks)
    sections = build_hierarchy(blocks)
    tables = extract_tables_from_pdf(pdf_path)
    num_pages = max(b["page_end"] for b in blocks)

    def add_ai_summary(section):
        text_content = ""

        for blk in section.get("blocks", []):
            text_content += blk["text"] + "\n"

        if len(text_content.strip()) > 30:
            section["summary"] = ai_summarize(text_content)
        else:
            section["summary"] = ""

        for sub in section.get("subsections", []):
            add_ai_summary(sub)

    for sec in sections:
        add_ai_summary(sec)

    return {
        "file_name": pdf_path,
        "num_pages": num_pages,
        "sections": sections,
        "tables": tables
    }


st.set_page_config(page_title="AI PDF Hierarchy Extractor", layout="wide")
st.title("📄 AI-Powered PDF Document Structure Extractor")
st.write("Extract headings, hierarchy, tables, and AI summaries using Gemini + OCR + NLP.")

uploaded_pdf = st.file_uploader("Upload PDF File", type=["pdf"])
enable_ai = st.checkbox("Enable AI Summaries (Gemini)", value=True)

if uploaded_pdf is not None:
    st.success("PDF Uploaded Successfully!")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_pdf.read())
        temp_pdf_path = tmp.name

    if st.button("🚀 Start Extraction"):
        with st.spinner("Processing PDF... please wait ⏳"):
            result = process_pdf(temp_pdf_path)

        st.success("🎉 Extraction Completed!")

        if enable_ai:
            st.subheader("🤖 Full Document AI Summary")
            full_text = ""

            for sec in result["sections"]:
                for blk in sec.get("blocks", []):
                    full_text += blk["text"] + "\n"

            st.write(ai_summarize(full_text))

        st.subheader("📦 JSON Output")
        st.json(result)

        st.download_button(
            "⬇ Download JSON",
            json.dumps(result, indent=2),
            "document_structure.json",
            "application/json"
        )

        st.subheader("📚 Document Outline")

        def show_outline(section, level=0):
            indent = "&nbsp;" * (level * 4)
            st.markdown(f"{indent} *{section['heading']}*", unsafe_allow_html=True)

            if enable_ai and section.get("summary"):
                st.markdown(f"{indent} <i>{section['summary']}</i>", unsafe_allow_html=True)

            for sub in section["subsections"]:
                show_outline(sub, level + 1)

        for sec in result["sections"]:
            show_outline(sec)

        st.subheader("📊 Extracted Tables")

        if not result["tables"]:
            st.info("No tables found.")
        else:
            for i, tbl in enumerate(result["tables"]):
                st.write(f"### Table {i+1} (Page {tbl['page']})")
                st.table(tbl["rows"])

    os.remove(temp_pdf_path)