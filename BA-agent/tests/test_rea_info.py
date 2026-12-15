"""rea-info.md: what the requester gives before an REA survey (link or app, basis for the survey, accounts)."""
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
BA_ROOT = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import rea_info_check  # noqa: E402

PASSWORD = "Mat-khau-that-123"


def info(kind="web", entry="https://staging.example.test", environment="staging", basis="client-system-written-consent",
         date="15/12/2026", automated="Có", granted="Nguyễn Văn A, Giám đốc CNTT", reference="evidence/email-xac-nhan.pdf",
         legal="", accounts=None) -> str:
    rows = accounts if accounts is not None else [("admin", "qa.admin", PASSWORD, "tài khoản test")]
    table = "".join(f"| {r} | {u} | {p} | {n} |\n" for r, u, p, n in rows)
    return f"""# THÔNG TIN KHẢO SÁT BẰNG REA

## 1. Mục tiêu

| Trường | Giá trị |
|---|---|
| Tên sản phẩm | Hệ thống quản lý tài sản |
| Loại mục tiêu | {kind} |
| Link web hoặc đường dẫn ứng dụng | {entry} |
| Môi trường | {environment} |
| Phạm vi cần khảo sát | Danh sách tài sản, vai trò admin |
| Ngoài phạm vi | Thanh toán |

## 2. Căn cứ được phép khảo sát

| Trường | Giá trị |
|---|---|
| Căn cứ | {basis} |
| Người cấp phép (tên, chức vụ) | {granted} |
| Ngày xác nhận | {date} |
| Phạm vi được phép | staging.example.test, vai trò admin, tài khoản test |
| Cho dùng công cụ tự động (REA) | {automated} |
| Nơi lưu văn bản xác nhận | {reference} |
| Ý kiến pháp lý (sản phẩm bên thứ ba) | {legal} |

## 3. Tài khoản đăng nhập

| Vai trò | Tên đăng nhập | Mật khẩu | Ghi chú |
|---|---|---|---|
{table}"""


class ReaInfoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def check(self, text, ignored=True, environ=None):
        path = self.root / "rea-info.md"
        path.write_text(text, encoding="utf-8")
        with mock.patch.object(rea_info_check, "git_ignored", return_value=ignored):
            return rea_info_check.check(path, environ={} if environ is None else environ)

    def test_complete_file_is_usable_and_yields_the_manifest_authorization(self):
        result = self.check(info())
        self.assertEqual(([], []), (result["errors"], result["warnings"]))
        self.assertEqual("https://staging.example.test", result["target"]["entry"])
        self.assertEqual({
            "basis": "client-system-written-consent", "granted_by": "Nguyễn Văn A, Giám đốc CNTT", "date": "2026-12-15",
            "scope": "staging.example.test, vai trò admin, tài khoản test", "reference": "evidence/email-xac-nhan.pdf", "automated_capture": True,
        }, result["authorization"])

    def test_blank_template_is_not_usable(self):
        template = (BA_ROOT / "BA-document-rule" / "templates" / "rea-info-template.md").read_text(encoding="utf-8")
        errors = self.check(template)["errors"]
        self.assertTrue(any("Loại mục tiêu" in e for e in errors))
        self.assertTrue(any("Link web" in e for e in errors))
        self.assertTrue(any("Căn cứ" in e for e in errors))

    def test_password_is_never_reported(self):
        path = self.root / "rea-info.md"
        path.write_text(info(), encoding="utf-8")
        for argv in ([str(path)], [str(path), "--json"], [str(path), "--manifest-authorization"]):
            out = io.StringIO()
            with mock.patch.object(rea_info_check, "git_ignored", return_value=True), contextlib.redirect_stdout(out):
                rea_info_check.main(argv)
            self.assertNotIn(PASSWORD, out.getvalue(), argv)
        out = io.StringIO()
        with mock.patch.object(rea_info_check, "git_ignored", return_value=True), contextlib.redirect_stdout(out):
            rea_info_check.main([str(path), "--json"])
        self.assertEqual({"source": "inline"}, json.loads(out.getvalue())["accounts"][0]["password"])

    def test_inline_password_needs_a_git_ignored_file(self):
        self.assertTrue(any("git không bỏ qua" in e for e in self.check(info(), ignored=False)["errors"]))
        self.assertTrue(any("không kiểm được .gitignore" in w for w in self.check(info(), ignored=None)["warnings"]))
        env_only = info(accounts=[("admin", "qa.admin", "env:REA_PW_ADMIN", "")])
        self.assertEqual([], self.check(env_only, ignored=False, environ={"REA_PW_ADMIN": "x"})["errors"])

    def test_env_reference_warns_when_the_variable_is_not_set(self):
        text = info(accounts=[("admin", "qa.admin", "env:REA_PW_ADMIN", "")])
        self.assertTrue(any("REA_PW_ADMIN chưa được đặt" in w for w in self.check(text)["warnings"]))
        self.assertEqual({"source": "env", "variable": "REA_PW_ADMIN"}, self.check(text)["accounts"][0]["password"])

    def test_account_without_username_or_password_is_an_error(self):
        errors = self.check(info(accounts=[("admin", "", "", ""), ("hr", "qa.hr", "", "")]))["errors"]
        self.assertTrue(any("admin: thiếu tên đăng nhập" in e for e in errors))
        self.assertTrue(any("hr: thiếu mật khẩu" in e for e in errors))
        self.assertEqual([], self.check(info(accounts=[]))["errors"])  # no login needed

    def test_target_rules(self):
        self.assertTrue(any("Loại mục tiêu" in e for e in self.check(info(kind="mobile"))["errors"]))
        self.assertTrue(any("user" in e.lower() or "URL" in e for e in self.check(info(entry="https://qa:pw@staging.example.test"))["errors"]))
        self.assertTrue(any("nên là link http" in w for w in self.check(info(entry="staging.example.test"))["warnings"]))
        self.assertTrue(any("production" in w for w in self.check(info(environment="production"))["warnings"]))
        self.assertEqual([], self.check(info(kind="electron", entry="D:/apps/app.asar"))["errors"])

    def test_authorization_rules_are_the_same_as_the_audit(self):
        incomplete = self.check(info(granted="", reference="", automated="Không"))["warnings"]
        found = " ".join(incomplete)
        for key in ("granted_by", "reference", "automated_capture"):
            self.assertIn(f"authorization.{key}", found)
        third = self.check(info(basis="third-party-product", granted="", date="", reference="", automated=""))["warnings"]
        self.assertTrue(any("legal_review" in w for w in third))
        self.assertTrue(any("chưa rõ căn cứ" in w for w in self.check(info(basis="unknown"))["warnings"]))

    def test_accounts_become_environment_variables_for_one_command_only(self):
        text = info(accounts=[("admin", "qa.admin", PASSWORD, ""), ("Quản trị đặc biệt", "qa.quantri", "env:REA_PW_QT", "")])
        path = self.root / "rea-info.md"
        path.write_text(text, encoding="utf-8")
        dump = self.root / "env.json"
        probe = "import json, os, sys; json.dump({k: v for k, v in os.environ.items() if k.startswith('REA_')}, open(sys.argv[1], 'w', encoding='utf-8'))"
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict("os.environ", {"REA_PW_QT": "mat-khau-tu-env"}), mock.patch.object(rea_info_check, "git_ignored", return_value=True), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = rea_info_check.main([str(path), "--run", "--", sys.executable, "-c", probe, str(dump)])
        self.assertEqual(0, code)
        seen = json.loads(dump.read_text(encoding="utf-8"))
        self.assertEqual("qa.admin", seen["REA_ADMIN_USER"])
        self.assertEqual(PASSWORD, seen["REA_ADMIN_PASSWORD"])
        self.assertEqual("mat-khau-tu-env", seen["REA_QUAN_TRI_DAC_BIET_PASSWORD"])
        self.assertIn("REA_ADMIN_PASSWORD", err.getvalue())  # names are announced, values never
        for secret in (PASSWORD, "mat-khau-tu-env"):
            self.assertNotIn(secret, out.getvalue() + err.getvalue())
        self.assertNotIn("REA_ADMIN_USER", __import__("os").environ)  # the parent process is untouched

    def test_run_refuses_incomplete_info_and_missing_commands(self):
        path = self.root / "rea-info.md"
        path.write_text(info(entry=""), encoding="utf-8")
        with mock.patch.object(rea_info_check, "git_ignored", return_value=True), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(1, rea_info_check.main([str(path), "--run", "--", sys.executable, "-c", "pass"]))
            path.write_text(info(), encoding="utf-8")
            self.assertEqual(2, rea_info_check.main([str(path), "--run"]))
            self.assertEqual(2, rea_info_check.main([str(path), "--run", "--", "lenh-khong-ton-tai-xyz"]))
            path.write_text(info(accounts=[("admin", "a", "env:REA_KHONG_CO", "")]), encoding="utf-8")
            self.assertEqual(1, rea_info_check.main([str(path), "--run", "--", sys.executable, "-c", "pass"]))

    def test_variable_names_are_listed_without_values(self):
        result = self.check(info(accounts=[("admin", "qa.admin", PASSWORD, ""), ("hr", "qa.hr", PASSWORD, "")]))
        self.assertEqual(["REA_ADMIN_PASSWORD", "REA_ADMIN_USER", "REA_HR_PASSWORD", "REA_HR_USER"], result["environment_variables"])
        self.assertNotIn(PASSWORD, json.dumps(result, ensure_ascii=False))

    def test_exit_codes(self):
        path = self.root / "rea-info.md"
        path.write_text(info(), encoding="utf-8")
        out = io.StringIO()
        with mock.patch.object(rea_info_check, "git_ignored", return_value=True), contextlib.redirect_stdout(out):
            self.assertEqual(0, rea_info_check.main([str(path)]))
            path.write_text(info(kind="web", entry=""), encoding="utf-8")
            self.assertEqual(1, rea_info_check.main([str(path)]))
            self.assertEqual(2, rea_info_check.main([str(self.root / "khong-co.md")]))

    @unittest.skipUnless(shutil.which("git"), "git is not installed")
    def test_git_ignore_detection_and_the_repo_ignores_the_info_file(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / ".gitignore").write_text("rea-info.md\n", encoding="utf-8")
        (self.root / "rea-info.md").write_text("x", encoding="utf-8")
        (self.root / "other.md").write_text("x", encoding="utf-8")
        self.assertTrue(rea_info_check.git_ignored(self.root / "rea-info.md"))
        self.assertFalse(rea_info_check.git_ignored(self.root / "other.md"))
        with tempfile.TemporaryDirectory() as plain:
            (Path(plain) / "rea-info.md").write_text("x", encoding="utf-8")
            self.assertIsNone(rea_info_check.git_ignored(Path(plain) / "rea-info.md"))
        repo = BA_ROOT.parent
        if (repo / ".git").exists():
            self.assertTrue(rea_info_check.git_ignored(repo / "BA-agent" / "BA-Documents-Outsource" / "rea-info.md"))
            self.assertFalse(rea_info_check.git_ignored(BA_ROOT / "BA-document-rule" / "templates" / "rea-info-template.md"))


if __name__ == "__main__":
    unittest.main()
