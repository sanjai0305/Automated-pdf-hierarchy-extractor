def build_hierarchy(blocks):
    """
    Build a nested hierarchy of sections using a stack.

    Returns: list of top-level sections.
    """
    root = {
        "id": "root",
        "heading": None,
        "level": 0,
        "page_start": 1,
        "page_end": None,
        "blocks": [],
        "subsections": [],
    }
    stack = [root]
    counter = 0

    for b in blocks:
        if b.get("is_heading"):
            level = b["level"] or 1
            counter += 1

            node = {
                "id": str(counter),
                "heading": b["text"],
                "level": level,
                "page_start": b["page_start"],
                "page_end": b["page_end"],
                "blocks": [],
                "subsections": [],
            }

            # pop until we find a parent with lower level
            while stack and stack[-1]["level"] >= level:
                stack.pop()

            parent = stack[-1]
            parent["subsections"].append(node)
            stack.append(node)

        else:
            # attach content to the current section
            current = stack[-1]
            current["blocks"].append({
                "type": "paragraph",
                "text": b["text"],
                "page_start": b["page_start"],
                "page_end": b["page_end"],
            })
            current["page_end"] = b["page_end"]

    return root["subsections"]
