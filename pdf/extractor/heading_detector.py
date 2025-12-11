# heading_detector.py
import re
import statistics
from extractor.ai_support import ai_classify_heading


def compute_font_stats(blocks):
    """
    Provide median, max, min font size.
    Prevents import errors in UI and main.
    """
    sizes = [b.get("font_size", 0) for b in blocks if b.get("font_size")]
    if not sizes:
        return {"median": 10, "max": 10, "min": 10}

    return {
        "median": statistics.median(sizes),
        "max": max(sizes),
        "min": min(sizes)
    }


def rule_based_heading(block, font_stats):
    text = block["text"]
    size = block["font_size"]
    median = font_stats["median"]

    if not text.strip():
        return False

    if size >= median + 1.5:
        return True

    if re.match(r"^\d+(\.\d+)*\.?\s+", text):
        return True

    if len(text.split()) <= 8 and text.isupper():
        return True

    return False


def is_heading(block, font_stats):
    # Try AI first
    ai_res = ai_classify_heading(block["text"])
    if ai_res["is_heading"]:
        block["level"] = ai_res["level"]
        return True

    # Fallback
    return rule_based_heading(block, font_stats)


def assign_heading_levels(blocks):
    """
    Assign level to rule-based headings.
    AI headings already have a level.
    """
    headings = [b for b in blocks if b.get("is_heading")]

    # Handle rule-based headings without AI level
    unassigned = [b for b in headings if b.get("level") is None]

    if unassigned:
        sizes = sorted(
            {round(b["font_size"], 1) for b in unassigned},
            reverse=True
        )
        size_to_level = {sz: i + 1 for i, sz in enumerate(sizes)}

        for b in unassigned:
            text = b["text"]
            m = re.match(r"^(\d+(\.\d+)).", text)
            if m:
                b["level"] = m.group(1).count(".") + 1
            else:
                b["level"] = size_to_level[round(b["font_size"], 1)]

    # Fallback default
    for b in headings:
        if b.get("level") is None:
            b["level"] = 1