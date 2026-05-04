#!/usr/bin/env python3
"""
Rebuild graph data + inject into HTML files.

Usage:
    python3 scripts/build.py

Reads:
    data/juggl_export.json   (export from Juggl plugin)
Writes:
    data/graph_2d.json       (compact format for Sigma.js)
    data/graph_3d.json       (compact format for 3d-force-graph)
    index.html               (3D, with embedded data)
    index_2d.html            (2D, with embedded data)
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Path to your Obsidian vault. Change this if your vault is elsewhere.
VAULT_PATH = os.path.expanduser(
    "~/Library/Mobile Documents/com~apple~CloudDocs/obsidian/dogtime/dogtime"
)

# File extensions whose nodes are excluded from the graph entirely.
EXCLUDED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".tiff", ".canvas"}


def read_note_preview(node_path):
    """Return (preview_text, sources_list) for a node's .md file, or (None, [])."""
    if not node_path.endswith(".md"):
        return None, []
    full_path = os.path.join(VAULT_PATH, node_path)
    if not os.path.exists(full_path):
        return None, []
    try:
        with open(full_path, encoding="utf-8") as f:
            content = f.read()
    except OSError:
        return None, []

    # Strip YAML frontmatter (--- ... ---)
    content = re.sub(r"^---\s*\n.*?\n---\s*\n?", "", content, flags=re.DOTALL)

    # Collect up to 2 non-empty, non-header paragraphs
    collected = []
    for para in re.split(r"\n\s*\n", content.strip()):
        para = para.strip()
        if not para:
            continue
        if re.match(r"^#{1,6}\s", para) or re.match(r"^[-*_]{3,}$", para):
            continue
        collected.append(para)
        if len(collected) == 2:
            break
    preview = "\n\n".join(collected)[:600] if collected else None

    # Up to 2 bare URLs, trailing punctuation stripped
    urls = re.findall(r"https?://[^\s)>\]\"']+", content)
    sources = []
    for url in urls:
        url = url.rstrip(".,;:!?")
        if url not in sources:
            sources.append(url)
        if len(sources) == 2:
            break

    return preview, sources


def load_juggl(path):
    with open(path) as f:
        return json.load(f)


def to_2d_format(juggl):
    """Sigma.js / Graphology friendly: nodes have key/x/y/folder, edges have source/target."""
    nodes = []
    excluded_ids = set()
    for n in juggl["elements"]["nodes"]:
        d = n["data"]
        p = n.get("position", {"x": 0, "y": 0})
        path = d.get("path", "")
        folder = path.split("/")[0] if "/" in path else "general"
        ext = os.path.splitext(path)[1].lower()
        if ext in EXCLUDED_EXTENSIONS:
            excluded_ids.add(d["id"])
            continue
        nodes.append({
            "key": d["id"],
            "label": d["name"],
            "x": p["x"],
            "y": -p["y"],
            "degree": d.get("degree", 1),
            "folder": folder,
            "path": path,
        })

    seen = set()
    edges = []
    for e in juggl["elements"].get("edges", []):
        s, t = e["data"]["source"], e["data"]["target"]
        if s in excluded_ids or t in excluded_ids:
            continue
        key = (s, t) if s < t else (t, s)
        if key in seen or s == t:
            continue
        seen.add(key)
        edges.append({"source": s, "target": t})

    return {"nodes": nodes, "edges": edges}


def to_3d_format(juggl):
    """3d-force-graph friendly: nodes have id/name/val, links have source/target."""
    nodes = []
    excluded_ids = set()
    for n in juggl["elements"]["nodes"]:
        d = n["data"]
        path = d.get("path", "")
        folder = path.split("/")[0] if "/" in path else "general"
        ext = os.path.splitext(path)[1].lower()
        if ext in EXCLUDED_EXTENSIONS:
            excluded_ids.add(d["id"])
            continue
        preview, sources = read_note_preview(path)
        nodes.append({
            "id": d["id"],
            "name": d["name"],
            "val": d.get("degree", 1),
            "folder": folder,
            "path": path,
            "degree": d.get("degree", 1),
            "preview": preview,
            "sources": sources,
        })

    seen = set()
    links = []
    for e in juggl["elements"].get("edges", []):
        s, t = e["data"]["source"], e["data"]["target"]
        if s in excluded_ids or t in excluded_ids or s == t:
            continue
        key = (s, t) if s < t else (t, s)
        if key in seen:
            continue
        seen.add(key)
        links.append({"source": s, "target": t})

    return {"nodes": nodes, "links": links}


def inject(html_path, data):
    """Replace the GRAPH_DATA = {...} literal in an HTML file with new JSON."""
    with open(html_path) as f:
        html = f.read()

    new_literal = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # Match the entire GRAPH_DATA literal, regardless of how it was previously
    # serialized. This regex looks for `const GRAPH_DATA = {...};` non-greedy.
    pattern = re.compile(
        r"(const GRAPH_DATA = )(\{.*?\})(;)", re.DOTALL
    )
    if not pattern.search(html):
        sys.exit(f"Could not find GRAPH_DATA literal in {html_path}")

    new_html = pattern.sub(lambda m: m.group(1) + new_literal + m.group(3), html, count=1)
    with open(html_path, "w") as f:
        f.write(new_html)


def main():
    juggl_path = os.path.join(ROOT, "data", "juggl_export.json")
    if not os.path.exists(juggl_path):
        sys.exit(f"Missing input file: {juggl_path}\n"
                 f"Place your Juggl export there first.")

    juggl = load_juggl(juggl_path)
    print(f"Loaded {len(juggl['elements']['nodes'])} nodes, "
          f"{len(juggl['elements'].get('edges', []))} edges")

    data_2d = to_2d_format(juggl)
    data_3d = to_3d_format(juggl)

    with open(os.path.join(ROOT, "data", "graph_2d.json"), "w") as f:
        json.dump(data_2d, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(ROOT, "data", "graph_3d.json"), "w") as f:
        json.dump(data_3d, f, ensure_ascii=False, separators=(",", ":"))
    print("Wrote data/graph_2d.json and data/graph_3d.json")

    inject(os.path.join(ROOT, "index.html"), data_3d)
    inject(os.path.join(ROOT, "index_2d.html"), data_2d)
    print("Updated index.html (3D) and index_2d.html (2D)")
    print("Done.")


if __name__ == "__main__":
    main()
