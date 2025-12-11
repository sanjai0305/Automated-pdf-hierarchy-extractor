import re
import statistics

def compute_font_stats(blocks):
    sizes = [b["font_size"] for b in blocks if b.get("font_size")]
    if not sizes:
        return {"median": 10, "max": 10, "min": 10}
    return {
        "median": statistics.median(sizes),
        "max": max(sizes),
        "min": min(sizes),
    }

def is_numbered_heading(text):
    return bool(re.match(r"^\d+(\.\d+)*\.?\s+", text.strip()))

def get_numbering_depth(text):
    m = re.match(r"^(\d+(\.\d+)*)", text.strip())
    if not m:
        return None
    return m.group(1).count(".") + 1

def is_all_caps_heading(text):
    cleaned = re.sub(r"[^A-Za-z]", "", text)
    return cleaned.isupper() and len(text.split()) <= 8

def is_center_aligned(block, page_width=600, tolerance=50):
    if "lines" not in block or not block["lines"]:
        return False
    first = block["lines"][0]
    if "words" not in first or not first["words"]:
        return False
    left = first["words"][0]["x0"]
    right = first["words"][-1]["x1"]
    center = (left + right) / 2
    page_center = page_width / 2
    return abs(center - page_center) <= tolerance

def compute_vertical_spacing(prev_block, current_block):
    if not prev_block or not current_block:
        return 0
    prev_bottom = prev_block["lines"][-1]["y_bottom"]
    curr_top = current_block["lines"][0]["y_top"]
    return curr_top - prev_bottom

def has_large_spacing(prev_block, curr_block, threshold=20):
    gap = compute_vertical_spacing(prev_block, curr_block)
    return gap > threshold

def clean_text(text):
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def compute_heading_confidence(block, font_stats):
    text = block["text"]
    score = 0
    if block["font_size"] > font_stats["median"]:
        score += 0.3
    if is_numbered_heading(text):
        score += 0.4
    if is_all_caps_heading(text):
        score += 0.2
    if len(text.split()) <= 6:
        score += 0.1
    return min(score, 1.0)
