def group_lines_into_blocks(lines, max_gap=6.0, size_tolerance=1.0):
    """
    Group lines into blocks (paragraph-like) based on vertical gap and font similarity.
    """
    blocks = []
    current_block = []
    prev = None

    for line in lines:
        if not line["text"].strip():
            continue

        if prev is None:
            current_block = [line]
        else:
            gap = line["y_top"] - prev["y_bottom"]
            same_page = line["page"] == prev["page"]
            similar_size = abs(line["font_size"] - prev["font_size"]) <= size_tolerance

            if same_page and similar_size and gap < max_gap:
                current_block.append(line)
            else:
                # flush old block
                blocks.append(current_block)
                current_block = [line]

        prev = line

    if current_block:
        blocks.append(current_block)

    structured_blocks = []
    for blk in blocks:
        pages = {l["page"] for l in blk}
        structured_blocks.append({
            "text": " ".join(l["text"] for l in blk).strip(),
            "page_start": min(pages),
            "page_end": max(pages),
            "font_size": sum(l["font_size"] for l in blk) / len(blk),
            "lines": blk
        })

    return structured_blocks
