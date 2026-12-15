"""Inventory editable BA diagrams before a diagram-design redraw."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# Same fence rules as diagram-design's mermaid_extract.py, so `--diagram N` points at the block listed here:
# a Mermaid example inside another fence (```text, ````markdown) is not a diagram of the document.
FENCE_OPEN = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
TOP_LEVEL_FENCE = re.compile(r"^ {0,3}[`~]")
SKIP_DIRS = {".git", "node_modules", "tests", "dist", "__pycache__"}
SUPPORTED = {"flowchart", "flowchart-elk", "graph", "sequenceDiagram", "stateDiagram-v2", "stateDiagram", "erDiagram", "quadrantChart", "sankey-beta", "sankey", "classDiagram", "classDiagram-v2", "gitGraph"}


def diagram_kind(body: list[str]) -> str:
    """First word of the diagram, after any `---` front-matter and `%%` directives."""
    lines = iter(body)
    first = next((x for x in lines if x.strip()), "")
    if first.strip() == "---":  # front-matter: skip to its closing line
        for line in lines:
            if line.strip() == "---":
                break
        first = next((x for x in lines if x.strip() and not x.lstrip().startswith("%%")), "")
    else:
        while first.lstrip().startswith("%%"):
            first = next((x for x in lines if x.strip()), "")
    return first.split()[0] if first.strip() else "unknown"


def mermaid_blocks(path: Path) -> list[dict[str, object]]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    blocks: list[dict[str, object]] = []
    start: int | None = None
    fence = ""
    capture = False
    body: list[str] = []
    for number, line in enumerate(lines, 1):
        if start is None:
            match = FENCE_OPEN.match(line)
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                is_mermaid = match.group(2).strip().casefold() == "mermaid"
                if is_mermaid or TOP_LEVEL_FENCE.match(line):
                    start, fence, capture, body = number, match.group(1), is_mermaid, []
            continue
        closes = re.match(rf"^\s*{re.escape(fence[0])}{{{len(fence)},}}\s*$", line)
        if closes and (capture or TOP_LEVEL_FENCE.match(line)):
            if capture:
                kind = diagram_kind(body)
                blocks.append({"line": start, "kind": kind, "source_format": "mermaid", "render_policy": "import-mermaid" if kind in SUPPORTED else "manual-redraw"})
            start, fence, capture, body = None, "", False, []
        elif capture:
            body.append(line)
    return blocks


def inventory(root: Path) -> list[dict[str, object]]:
    results: list[dict[str, object]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        relative = path.relative_to(root).as_posix()
        if path.suffix.lower() == ".bpmn":
            results.append({"path": relative, "line": None, "kind": "BPMN 2.0", "source_format": "bpmn", "render_policy": "preserve-bpmn"})
        elif path.suffix.lower() == ".md":
            try:
                blocks = mermaid_blocks(path)
            except (OSError, UnicodeError):
                continue
            for index, block in enumerate(blocks):
                results.append({"path": relative, "diagram": index, **block})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Thư mục BA-agent hoặc bộ tài liệu")
    parser.add_argument("--json", action="store_true", help="In JSON để dùng trong bước vẽ lại")
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("root phải là thư mục tồn tại")
    items = inventory(args.root)
    if args.json:
        print(json.dumps({"root": str(args.root), "count": len(items), "diagrams": items}, ensure_ascii=False, indent=2))
    else:
        for item in items:
            place = f"{item['path']}:{item['line']}" if item["line"] else item["path"]
            print(f"{place} | {item['kind']} | {item['render_policy']}")
        print(f"Tổng: {len(items)} sơ đồ nguồn")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
