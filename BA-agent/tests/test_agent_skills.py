"""The ba-rea and ba-diagram skills: one source (BA-agent/.agents/skills), one copy for Claude Code (.claude/skills)."""
import re
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
BA_ROOT = SCRIPTS.parent
REPO = BA_ROOT.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import sync_agent_skills  # noqa: E402

SOURCE = BA_ROOT / ".agents" / "skills"
COPIES = REPO / ".claude" / "skills"
# Named in the skills but living outside BA-agent/ or created per survey, so not checked on disk.
EXTERNAL = {"rea-info.md", "reconstruction-manifest.json", "mermaid_extract.py", "self_check.py", "verify_geometry.py"}
FILE_TOKEN = re.compile(r"`([A-Za-z0-9_./-]+\.(?:md|py|json))`")
COMMAND = re.compile(r"`python scripts/(\w+\.py)([^`]*)`")


def skills():
    return sorted(SOURCE.glob("*/SKILL.md"))


class AgentSkillTests(unittest.TestCase):
    def test_both_skills_exist(self):
        self.assertEqual(["ba-diagram", "ba-rea"], [p.parent.name for p in skills()])

    def test_claude_code_copies_match_the_source(self):
        self.assertEqual([], sync_agent_skills.sync(SOURCE, COPIES, check=True), "chạy python BA-agent/scripts/sync_agent_skills.py")

    def test_sync_copies_and_then_reports_in_step(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            self.assertEqual(["ba-diagram", "ba-rea"], sync_agent_skills.sync(SOURCE, target))
            self.assertEqual([], sync_agent_skills.sync(SOURCE, target, check=True))
            (target / "ba-rea" / "SKILL.md").write_text("sửa tay", encoding="utf-8")
            self.assertEqual(["ba-rea"], sync_agent_skills.sync(SOURCE, target, check=True))

    def test_frontmatter_has_the_name_of_its_folder_and_a_description(self):
        for path in skills():
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            match = re.match(r"---\nname: ([\w-]+)\ndescription: (.+)\n---\n", text)
            self.assertIsNotNone(match, path)
            self.assertEqual(path.parent.name, match.group(1))
            self.assertIn(f"/{path.parent.name}", match.group(2), "mô tả phải nêu cả cú pháp gọi trong Claude Code")
            self.assertIn(f"${path.parent.name}", match.group(2), "mô tả phải nêu cả cú pháp gọi trong Codex")

    def test_files_named_in_the_skills_exist(self):
        for path in skills():
            for token in FILE_TOKEN.findall(path.read_text(encoding="utf-8")):
                if token in EXTERNAL or token.startswith("../tool/"):
                    continue
                found = (BA_ROOT / token).exists() or ("/" not in token and (SCRIPTS / token).exists())  # a bare script name means scripts/
                self.assertTrue(found, f"{path.parent.name}: `{token}` không có trong BA-agent/")

    def test_flags_used_in_commands_exist_in_the_scripts(self):
        checked = 0
        for path in skills():
            for script, rest in COMMAND.findall(path.read_text(encoding="utf-8")):
                source = (SCRIPTS / script).read_text(encoding="utf-8")
                for flag in re.findall(r"--[a-z][a-z-]+", rest):
                    self.assertIn(f'"{flag}"', source, f"{path.parent.name}: {script} không có cờ {flag}")
                    checked += 1
        self.assertGreaterEqual(checked, 3)

    def test_credentials_rules_are_in_the_rea_skill(self):
        text = (SOURCE / "ba-rea" / "SKILL.md").read_text(encoding="utf-8")
        for needle in ("rea-info.md", "--run", "--manifest-authorization", "không nhận mật khẩu qua chat", "secrets"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
