"""Keep the Claude Code copies of the BA-agent skills in step with their source.

The skills live in BA-agent/.agents/skills/<name>/SKILL.md (Codex reads them from there when BA-agent/ is the working
folder). Claude Code reads project skills from <repo>/.claude/skills/<name>/SKILL.md. The text is the same in both
places, so the source is the only file to edit.

    python sync_agent_skills.py           copy the source skills to .claude/skills
    python sync_agent_skills.py --check   exit 1 when a copy is missing or differs

Exit codes: 0 in step (or copied); 1 --check found a difference; 2 no source skills.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

SOURCE = Path(__file__).resolve().parents[1] / ".agents" / "skills"
TARGET = Path(__file__).resolve().parents[2] / ".claude" / "skills"


def skill_files(source: Path) -> list[Path]:
    return sorted(source.glob("*/SKILL.md"))


def same_text(a: Path, b: Path) -> bool:
    """Equal apart from line endings (the working copy may be CRLF, the repository LF)."""
    return b.is_file() and a.read_bytes().replace(b"\r\n", b"\n") == b.read_bytes().replace(b"\r\n", b"\n")


def sync(source: Path = SOURCE, target: Path = TARGET, check: bool = False) -> list[str]:
    """Names of the skills whose copy was missing or different (and, unless `check`, has been rewritten)."""
    changed: list[str] = []
    for skill in skill_files(source):
        copy = target / skill.parent.name / "SKILL.md"
        if same_text(skill, copy):
            continue
        changed.append(skill.parent.name)
        if not check:
            copy.parent.mkdir(parents=True, exist_ok=True)
            copy.write_bytes(skill.read_bytes())
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="Chỉ kiểm tra, không ghi")
    args = parser.parse_args(argv)
    if not skill_files(SOURCE):
        print(f"LỖI: không có skill nào trong {SOURCE}")
        return 2
    changed = sync(check=args.check)
    if args.check:
        for name in changed:
            print(f"LỆCH: .claude/skills/{name}/SKILL.md khác hoặc thiếu so với BA-agent/.agents/skills/{name}/SKILL.md")
        print("Chạy `python BA-agent/scripts/sync_agent_skills.py` để cập nhật." if changed else "OK: các bản skill cho Claude Code khớp nguồn")
        return 1 if changed else 0
    print("Đã cập nhật: " + ", ".join(changed) if changed else "Các bản skill cho Claude Code đã khớp nguồn")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
