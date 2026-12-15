"""Check local REA and diagram-design prerequisites without installing anything.

Exit codes: 0 when REA can run (a `rea` command, or `npx`, plus a supported Node.js) and the diagram-design
skill is complete; 1 otherwise. Playwright is optional and never changes the exit code.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# BA-agent/scripts/integration_doctor.py -> workspace root is two levels up, so the check works from any directory.
DEFAULT_DIAGRAM_SKILL = Path(__file__).resolve().parents[2] / "tool" / "diagram-design" / "skills" / "diagram-design"
SKILL_FILES = ("SKILL.md", "scripts/mermaid_extract.py", "scripts/self_check.py", "scripts/verify_geometry.py")
PASSING = {"ok", "npx", "optional"}


def node_supported(version: str) -> bool:
    """REA 7.x engines: ^22.23.4 || ^24.22.1 || >=26.12.1."""
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", version.strip())
    if not match:
        return False
    current = tuple(map(int, match.groups()))
    return (current[0] == 22 and current >= (22, 23, 4)) or (current[0] == 24 and current >= (24, 22, 1)) or current >= (26, 12, 1)


def check(diagram_skill: Path) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    node = shutil.which("node")
    if not node:
        results.append({"tool": "node", "status": "missing", "detail": "Cài Node.js theo yêu cầu của phiên bản REA đang dùng"})
    else:
        try:
            version = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=5, check=True).stdout.strip()
            results.append({"tool": "node", "status": "ok" if node_supported(version) else "unsupported", "detail": f"{version}; REA cần 22.23.4+, 24.22.1+ hoặc 26.12.1+"})
        except (OSError, subprocess.SubprocessError):
            results.append({"tool": "node", "status": "error", "detail": "Không đọc được phiên bản Node.js"})
    rea, npx = shutil.which("rea"), shutil.which("npx")
    if rea:
        results.append({"tool": "rea", "status": "ok", "detail": rea})
    elif npx:
        results.append({"tool": "rea", "status": "npx", "detail": "Không có lệnh `rea`; chạy qua `npx rea-agents <lệnh>` (xem tool/rea/docs/getting-started/installation.md, mục One-off CLI use)"})
    else:
        results.append({"tool": "rea", "status": "missing", "detail": "Cài/đăng ký REA CLI hoặc MCP theo tài liệu đi kèm phiên bản, hoặc cài npm/npx để chạy `npx rea-agents`"})
    missing = [name for name in SKILL_FILES if not (diagram_skill / name).is_file()]
    results.append({
        "tool": "diagram-design",
        "status": "ok" if not missing else "missing",
        "detail": str(diagram_skill) if not missing else f"{diagram_skill}: thiếu {', '.join(missing)}",
    })
    has_playwright = importlib.util.find_spec("playwright") is not None
    results.append({
        "tool": "playwright",
        "status": "ok" if has_playwright else "optional",
        "detail": "Python package có sẵn (export_png.py của diagram-design còn cần `playwright install chromium`)" if has_playwright else "Chưa cài; chỉ cần khi xuất PNG bằng diagram-design (`pip install playwright`, `playwright install chromium`)",
    })
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--diagram-skill", type=Path, default=DEFAULT_DIAGRAM_SKILL, help="Thư mục skill diagram-design (mặc định: tool/diagram-design/skills/diagram-design cạnh BA-agent)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    results = check(args.diagram_skill)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for item in results:
            print(f"{item['status'].upper():11} {item['tool']}: {item['detail']}")
    return 0 if all(item["status"] in PASSING for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
