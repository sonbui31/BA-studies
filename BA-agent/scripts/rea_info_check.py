"""Read and check a `rea-info.md` (template: BA-document-rule/templates/rea-info-template.md).

    python rea_info_check.py <rea-info.md> [--json] [--manifest-authorization]
    python rea_info_check.py <rea-info.md> --run -- <lệnh REA ...>

`--run` puts every account into environment variables (`REA_<VAI_TRO>_USER`, `REA_<VAI_TRO>_PASSWORD`) for that one
command, so a scenario reads them through REA `secrets` and the password is never typed on a command line, printed,
or read by an agent. Read the file through this script, not by opening it.

The file holds what an REA survey needs from the requester: the link or application path, the basis on which the
survey is allowed, and the accounts to log in with. This script never prints a password: `--json` reports only
whether each password is written in the file or read from an environment variable.

Errors (exit 1): target kind, link/path or authorization basis missing or invalid; an account without a password;
passwords written in a file that git does not ignore. Warnings: the same rules as `reconstruction_audit.py` for the
authorization block, a production target, a web target that is not an http(s) link, an `env:` variable not set.
Exit codes: 0 usable (warnings allowed); 1 errors; 2 bad arguments or unreadable file.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reconstruction_audit import BASES, KINDS, URL_USERINFO, authorization_warnings  # noqa: E402

FIELDS = (
    ("product", ("tên sản phẩm",)),
    ("kind", ("loại mục tiêu",)),
    ("entry", ("link web", "đường dẫn ứng dụng")),
    ("environment", ("môi trường",)),
    ("scope", ("phạm vi cần khảo sát",)),
    ("out_of_scope", ("ngoài phạm vi",)),
    ("basis", ("căn cứ",)),
    ("granted_by", ("người cấp phép",)),
    ("date", ("ngày xác nhận",)),
    ("allowed_scope", ("phạm vi được phép",)),
    ("automated", ("cho dùng công cụ tự động",)),
    ("reference", ("nơi lưu văn bản",)),
    ("legal_review", ("ý kiến pháp lý",)),
)
PLACEHOLDER = re.compile(r"^\s*(\{\{.*\}\}|[—–-]*)\s*$", re.DOTALL)
ENV_REFERENCE = re.compile(r"^env:([A-Za-z_][A-Za-z0-9_]*)$")


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _value(cell: str) -> str:
    return "" if PLACEHOLDER.match(cell) else cell.strip()


def parse(text: str) -> dict:
    """Fields and accounts of the info file; empty values and `{{...}}` placeholders count as missing."""
    fields: dict[str, str] = {}
    accounts: list[dict] = []
    block: list[list[str]] = []
    lines = text.splitlines() + [""]
    for line in lines:
        if line.strip().startswith("|"):
            block.append(_cells(line))
            continue
        if len(block) >= 3:  # header, separator, at least one row
            header = [c.lower() for c in block[0]]
            rows = block[2:]
            if header[:1] == ["trường"]:
                for row in rows:
                    label = row[0].lower()
                    for key, needles in FIELDS:
                        if any(needle in label for needle in needles) and key not in fields:
                            fields[key] = _value(row[1]) if len(row) > 1 else ""
                            break
            elif "vai trò" in header and "tên đăng nhập" in header:
                for row in rows:
                    padded = row + [""] * (4 - len(row))
                    role, username, password, note = (_value(c) for c in padded[:4])
                    if role or username or password:
                        accounts.append({"role": role, "username": username, "password": password, "note": note})
        block = []
    return {"fields": fields, "accounts": accounts}


def _iso_date(value: str) -> str:
    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value.strip())
    if match:
        day, month, year = map(int, match.groups())
        try:
            return datetime.date(year, month, day).isoformat()
        except ValueError:
            return value
    return value.strip()


def _automated(value: str) -> bool | None:
    lowered = value.strip().lower()
    if lowered.startswith(("có", "co", "yes", "true")):
        return True
    if lowered.startswith(("không", "khong", "no", "false")):
        return False
    return None


def authorization_of(fields: dict) -> dict:
    """The `authorization` block of the manifest, from the info file."""
    block = {
        "basis": fields.get("basis", ""),
        "granted_by": fields.get("granted_by", ""),
        "date": _iso_date(fields.get("date", "")) if fields.get("date") else "",
        "scope": fields.get("allowed_scope", ""),
        "reference": fields.get("reference", ""),
        "legal_review": fields.get("legal_review", ""),
    }
    block = {key: value for key, value in block.items() if value}
    automated = _automated(fields.get("automated", ""))
    if automated is not None:
        block["automated_capture"] = automated
    return block


def role_slug(role: str, index: int) -> str:
    """ADMIN from "admin", QUAN_TRI from "Quản trị": the middle part of REA_<ROLE>_USER."""
    plain = unicodedata.normalize("NFKD", role.replace("đ", "d").replace("Đ", "D"))
    slug = re.sub(r"[^A-Za-z0-9]+", "_", "".join(c for c in plain if not unicodedata.combining(c))).strip("_").upper()
    return slug or f"ACCOUNT{index}"


def account_environment(rows: list[dict], environ: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    """(variables to set, errors). Values are secrets: callers must not print them."""
    variables: dict[str, str] = {}
    errors: list[str] = []
    for index, row in enumerate(rows, start=1):
        slug = role_slug(row["role"], index)
        password = row["password"]
        env = ENV_REFERENCE.match(password)
        if env:
            if env.group(1) not in environ:
                errors.append(f"biến môi trường {env.group(1)} chưa được đặt")
                continue
            password = environ[env.group(1)]
        for name, value in ((f"REA_{slug}_USER", row["username"]), (f"REA_{slug}_PASSWORD", password)):
            if name in variables:
                errors.append(f"hai tài khoản cùng cho ra biến {name}; đặt tên vai trò khác nhau")
            variables[name] = value
    return variables, errors


def git_ignored(path: Path) -> bool | None:
    """True/False when git can tell; None outside a repository or without git."""
    try:
        result = subprocess.run(["git", "-C", str(path.parent), "check-ignore", "-q", str(path.resolve())], capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return {0: True, 1: False}.get(result.returncode)


def check(path: Path, environ: dict[str, str] | None = None) -> dict:
    environ = os.environ if environ is None else environ
    parsed = parse(path.read_text(encoding="utf-8-sig"))
    fields, errors, warnings = parsed["fields"], [], []
    kind, entry = fields.get("kind", ""), fields.get("entry", "")
    if kind not in KINDS:
        errors.append("Loại mục tiêu: cần web, electron, android hoặc desktop")
    if not entry:
        errors.append("Link web hoặc đường dẫn ứng dụng: chưa điền")
    elif kind == "web" and not re.match(r"https?://", entry):
        warnings.append("Link web hoặc đường dẫn ứng dụng: mục tiêu web nên là link http(s)")
    if URL_USERINFO.search(entry):
        errors.append("Link web: không đặt tên đăng nhập và mật khẩu trong URL; ghi ở bảng tài khoản")
    if fields.get("environment", "").strip().lower() == "production":
        warnings.append("Môi trường: production; ưu tiên staging hoặc test, và không dùng dữ liệu người dùng thật")
    basis = fields.get("basis", "")
    if basis not in BASES:
        errors.append("Căn cứ: cần own-system, client-system-written-consent, third-party-product hoặc unknown")
    authorization = authorization_of(fields)
    if basis in BASES:
        warnings.extend(authorization_warnings(authorization))
    accounts, inline = [], 0
    for row in parsed["accounts"]:
        password = row["password"]
        env = ENV_REFERENCE.match(password)
        source = {"source": "env", "variable": env.group(1)} if env else ({"source": "inline"} if password else {"source": None})
        if source["source"] == "inline":
            inline += 1
        if not row["username"]:
            errors.append(f"Tài khoản {row['role'] or '?'}: thiếu tên đăng nhập")
        if not password:
            errors.append(f"Tài khoản {row['role'] or '?'}: thiếu mật khẩu (ghi trực tiếp hoặc env:TÊN_BIẾN)")
        elif env and env.group(1) not in environ:
            warnings.append(f"Tài khoản {row['role'] or '?'}: biến môi trường {env.group(1)} chưa được đặt")
        accounts.append({"role": row["role"], "username": row["username"], "password": source, "note": row["note"]})
    if inline:
        ignored = git_ignored(path)
        if ignored is False:
            errors.append("File chứa mật khẩu ghi trực tiếp nhưng git không bỏ qua nó; đổi tên thành rea-info.md (đã có trong .gitignore) hoặc dùng env:TÊN_BIẾN")
        elif ignored is None:
            warnings.append("File chứa mật khẩu ghi trực tiếp; không kiểm được .gitignore (ngoài repo git?). Không commit và không gửi file này")
    target = {key: fields.get(key, "") for key in ("product", "kind", "entry", "environment", "scope", "out_of_scope")}
    names = sorted(account_environment(parsed["accounts"], {"": ""} | dict(environ))[0])
    return {"target": target, "authorization": authorization, "accounts": accounts, "environment_variables": names, "errors": errors, "warnings": warnings}


def run_with_accounts(info: Path, command: list[str], result: dict) -> int:
    if not command:
        print("LỖI: --run cần lệnh đứng sau `--`")
        return 2
    if result["errors"]:
        for error in result["errors"]:
            print(f"LỖI: {error}", file=sys.stderr)
        print("Không chạy lệnh vì thông tin khảo sát chưa đủ.", file=sys.stderr)
        return 1
    variables, problems = account_environment(parse(info.read_text(encoding="utf-8-sig"))["accounts"], dict(os.environ))
    if problems:
        for problem in problems:
            print(f"LỖI: {problem}", file=sys.stderr)
        return 1
    print("Biến môi trường cho lệnh này: " + (", ".join(sorted(variables)) or "(không có tài khoản)"), file=sys.stderr)
    try:
        return subprocess.run(command, env={**os.environ, **variables}).returncode
    except OSError as exc:
        print(f"LỖI: không chạy được {command[0]}: {exc}", file=sys.stderr)
        return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("info", type=Path, help="rea-info.md")
    parser.add_argument("--json", action="store_true", help="In kết quả dạng JSON (không có mật khẩu)")
    parser.add_argument("--manifest-authorization", action="store_true", help="Chỉ in khối authorization để dán vào reconstruction-manifest.json")
    parser.add_argument("--run", action="store_true", help="Đặt biến môi trường tài khoản rồi chạy lệnh đứng sau `--`")
    argv = list(sys.argv[1:] if argv is None else argv)
    command: list[str] = []
    if "--" in argv:  # everything after `--` is the command; argparse must not see its flags
        split = argv.index("--")
        argv, command = argv[:split], argv[split + 1:]
    args = parser.parse_args(argv)
    if not args.info.is_file():
        print(f"LỖI: không tìm thấy {args.info}")
        return 2
    try:
        result = check(args.info)
    except (OSError, UnicodeError) as exc:
        print(f"LỖI: không đọc được {args.info}: {exc}")
        return 2
    if args.run:
        return run_with_accounts(args.info, command, result)
    if args.manifest_authorization:
        print(json.dumps(result["authorization"], ensure_ascii=False, indent=2))
    elif args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        target = result["target"]
        print(f"Mục tiêu: {target['product'] or '?'} ({target['kind'] or '?'}) {target['entry'] or '?'}")
        print(f"Căn cứ: {result['authorization'].get('basis', '?')}")
        for account in result["accounts"]:
            how = "ghi trong file" if account["password"]["source"] == "inline" else (f"biến {account['password']['variable']}" if account["password"]["source"] == "env" else "thiếu")
            print(f"Tài khoản {account['role'] or '?'}: {account['username'] or '?'} (mật khẩu: {how})")
        for error in result["errors"]:
            print(f"LỖI: {error}")
        for warning in result["warnings"]:
            print(f"CẢNH BÁO: {warning}")
        if not result["errors"]:
            print("OK: đủ thông tin để khảo sát" + (" (còn cảnh báo)" if result["warnings"] else ""))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
