"""Audit a product-reconstruction manifest before deriving BA requirements."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

SOURCE_ID = re.compile(r"^SRC-[A-Z0-9-]+$")
SCREEN_ID = re.compile(r"^SCR-\d{2,}$")
CLAIM_ID = re.compile(r"^OBS-\d{2,}$")
SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")
ARTIFACTS = {"dom", "accessibility", "screenshot", "network", "console", "url", "history", "storage", "script", "file", "ui"}
KINDS = {"web", "electron", "android", "desktop"}
STATUSES = {"observed", "inferred", "unverified", "confirmed"}
BASES = {"own-system", "client-system-written-consent", "third-party-product", "unknown"}
GUIDE = "core/product-reconstruction-guide.md mục 1"
IMAGE_MAGIC = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff", ".gif": b"GIF8"}
PARSE_LIMIT = 64 * 1024 * 1024  # larger Evidence files are searched for the id instead of parsed


# --- REA Evidence identity (evidence_format 2) -------------------------------------------------------------
# evidence_id = "ev_" + sha256 of the canonical JSON of the record's semantic content, exactly as REA's
# canonicalDigest.ts writes it: compact JSON, object keys sorted by UTF-16 code unit, strings and numbers as
# JavaScript's JSON.stringify prints them. Checked against REA's own serializer on edge cases (tests).
LONE_SURROGATE = re.compile("[\ud800-\udfff]")
SEMANTIC_KEYS = ("provider", "analysis_profile", "predicate_type", "operation", "parameters", "raw_result",
                 "normalized_result", "confidence", "authority", "environment", "limitations",
                 "relationship_coverage", "locations", "evidence_links")
BROWSER_CAPTURE = "rea.browser-scenario-capture"
SNAPSHOT_ARTIFACTS = {"dom", "accessibility", "screenshot", "url", "history", "storage"}
EVENT_ARTIFACTS = {"console", "network"}
CREDENTIAL_KEY = re.compile(r"pass(word|wd)?|secret|token|cookie|credential|api[_-]?key", re.IGNORECASE)
URL_USERINFO = re.compile(r"https?://[^/\s:@]+:[^/\s@]+@")


def js_number(x: int | float) -> str:
    """Number::toString from ECMAScript, i.e. what JSON.stringify writes for a finite number."""
    if isinstance(x, int):
        if abs(x) < 2**53:
            return str(x)
        x = float(x)  # JavaScript reads a larger integer as a double
    if x != x or x in (float("inf"), float("-inf")):
        raise ValueError("NaN và Infinity không có dạng JSON chuẩn")
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    _, digits, exponent = Decimal(repr(abs(x))).as_tuple()
    text = "".join(map(str, digits)).rstrip("0") or "0"
    n, k = len(digits) + exponent, len(text)
    if k <= n <= 21:
        return sign + text + "0" * (n - k)
    if 0 < n <= 21:
        return sign + text[:n] + "." + text[n:]
    if -6 < n <= 0:
        return sign + "0." + "0" * (-n) + text
    e = n - 1
    mantissa = text if k == 1 else text[0] + "." + text[1:]
    return f"{sign}{mantissa}e{'+' if e >= 0 else '-'}{abs(e)}"


def js_string(value: str) -> str:
    return LONE_SURROGATE.sub(lambda m: "\\u%04x" % ord(m.group()), json.dumps(value, ensure_ascii=False))


def canonical_json(value: object) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return js_number(value)
    if isinstance(value, str):
        return js_string(value)
    if isinstance(value, list):
        return "[" + ",".join(canonical_json(v) for v in value) + "]"
    if isinstance(value, dict):
        keys = sorted(value, key=lambda k: k.encode("utf-16-be"))  # UTF-16 code unit order, as JavaScript sorts
        return "{" + ",".join(js_string(k) + ":" + canonical_json(value[k]) for k in keys) + "}"
    raise TypeError(f"không phải JSON: {type(value).__name__}")


def evidence_id_of(record: dict) -> str:
    """The id REA gives a record with this content (evidence_format 2)."""
    subject = record.get("subject")
    content: dict = {"subject": subject["identity"] if isinstance(subject, dict) and "identity" in subject else subject}
    content.update({key: record[key] for key in SEMANTIC_KEYS if key in record})
    return "ev_" + hashlib.sha256(canonical_json(content).encode("utf-8")).hexdigest()


def captured_artifacts(record: dict) -> set[str]:
    """Artifact kinds a browser-scenario capture really holds (state `captured`), plus the event families it recorded."""
    found: set[str] = set()
    result = record.get("normalized_result")
    for step in (result.get("steps") if isinstance(result, dict) else None) or []:
        for name, info in ((step.get("artifacts") if isinstance(step, dict) else None) or {}).items():
            if isinstance(info, dict) and info.get("state") == "captured":
                found.add(name)
    capture = (record.get("parameters") or {}).get("capture") if isinstance(record.get("parameters"), dict) else None
    events = capture.get("events") if isinstance(capture, dict) else None
    found.update(e for e in (events or []) if e in EVENT_ARTIFACTS)
    return found


def _verify_record(sid: str, row: dict, record: dict, errors: list[str], warnings: list[str]) -> None:
    """The record must be what REA wrote (content matches its id) and hold the artifacts the manifest claims."""
    fmt = record.get("evidence_format")
    if fmt == 2:
        try:
            recomputed = evidence_id_of(record)
        except (TypeError, ValueError):
            recomputed = ""
        if recomputed != record.get("evidence_id"):
            errors.append(f"{sid}.evidence_id: nội dung bản ghi không khớp mã {record.get('evidence_id')}; file đã bị sửa hoặc không phải Evidence nguyên bản của REA")
    else:
        warnings.append(f"{sid}: evidence_format {fmt} chưa có cách kiểm nội dung, chỉ kiểm có mặt của evidence_id")
    if record.get("predicate_type") != BROWSER_CAPTURE:
        warnings.append(f"{sid}: loại Evidence {record.get('predicate_type')} chưa được kiểm artifact khai trong manifest")
        return
    held = captured_artifacts(record)
    declared = [a for a in row.get("artifacts") if isinstance(a, str)] if isinstance(row.get("artifacts"), list) else []
    for name in declared:
        if name in SNAPSHOT_ARTIFACTS | EVENT_ARTIFACTS and name not in held:
            errors.append(f"{sid}.artifacts: khai {name} nhưng Evidence không thu {name} (xem capture.at_end và capture.events của kịch bản)")
    result = record.get("normalized_result")
    completeness = result.get("completeness") if isinstance(result, dict) else None
    if isinstance(completeness, dict) and completeness.get("status") != "complete":
        warnings.append(f"{sid}: capture chưa hoàn tất (status={completeness.get('status')}, thiếu {completeness.get('missing_sections')}); không dùng làm bằng chứng đủ")


def _credential_warnings(node: object, path: str = "") -> list[str]:
    """A manifest is handed over: no password, token, cookie or user:pass@ URL belongs in it."""
    out: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}" if path else str(key)
            if isinstance(value, str) and value.strip() and CREDENTIAL_KEY.search(str(key)):
                out.append(f"{here}: có vẻ là credential; không ghi mật khẩu, token hoặc cookie vào manifest (truyền qua biến môi trường, guide mục 3)")
            else:
                out.extend(_credential_warnings(value, here))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            out.extend(_credential_warnings(value, f"{path}[{index}]"))
    elif isinstance(node, str) and URL_USERINFO.search(node):
        out.append(f"{path}: URL chứa user:mật khẩu; bỏ phần đăng nhập khỏi URL")
    return out


def _rea_records(data: object) -> list[dict] | None:
    """The Evidence records of a file saved with `rea ... --evidence_output`: a bundle (`records`) or one record."""
    if isinstance(data, dict) and isinstance(data.get("records"), list):
        return [r for r in data["records"] if isinstance(r, dict)]
    if isinstance(data, dict) and isinstance(data.get("evidence_id"), str):
        return [data]
    return None


def _file_contains(file_path: Path, needle: str) -> bool:
    """Chunked search, so a very large Evidence file is not loaded whole."""
    pattern = needle.encode("utf-8")
    tail = b""
    with file_path.open("rb") as handle:
        while chunk := handle.read(8 * 1024 * 1024):
            if pattern in tail + chunk:
                return True
            tail = (tail + chunk)[-len(pattern):]
    return False


def _check_source_content(sid: str, row: dict, file_path: Path, errors: list[str], warnings: list[str]) -> None:
    """The file behind a source must be what the manifest says it is, not just exist."""
    claimed = row.get("evidence_id")
    if row.get("kind") == "rea":
        if file_path.stat().st_size > PARSE_LIMIT:
            if isinstance(claimed, str) and claimed.strip() and not _file_contains(file_path, claimed):
                errors.append(f"{sid}.evidence_id: {claimed} không có trong file {row['path']}")
            warnings.append(f"{sid}.path: file Evidence lớn hơn 64 MB, chỉ kiểm tra có chứa evidence_id, chưa kiểm cấu trúc")
            return
        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            errors.append(f"{sid}.path: không phải file JSON Evidence của REA (lưu bằng --evidence_output)")
            return
        records = _rea_records(data)
        if records is None:
            errors.append(f"{sid}.path: JSON không có `records` hoặc `evidence_id` của Evidence REA")
            return
        if not (isinstance(claimed, str) and claimed.strip()):
            return
        matched = [r for r in records if r.get("evidence_id") == claimed]
        if not matched:
            held = ", ".join(str(r.get("evidence_id")) for r in records[:3])
            errors.append(f"{sid}.evidence_id: {claimed} không có trong file {row['path']} (file có: {held}). Dùng mã của bản ghi trong file, không phải mã của bản tóm tắt in ra màn hình")
            return
        _verify_record(sid, row, matched[0], errors, warnings)
        return
    magic = IMAGE_MAGIC.get(file_path.suffix.lower())
    if magic:
        with file_path.open("rb") as handle:
            if handle.read(len(magic)) != magic:
                errors.append(f"{sid}.path: file {file_path.suffix} không phải ảnh hợp lệ")


def _authorization_warnings(auth: object) -> list[str]:
    """Warnings only: the person in charge decides, but a missing basis must be visible in the handover."""
    if auth is None:
        return [f"authorization: chưa khai báo căn cứ được phép khảo sát ({GUIDE}); có URL và tài khoản chưa phải là được phép"]
    if not isinstance(auth, dict):
        return ["authorization: cần object"]

    def text(key: str) -> bool:
        value = auth.get(key)
        return isinstance(value, str) and bool(value.strip())

    out: list[str] = []
    basis = auth.get("basis")
    if basis not in BASES:
        return ["authorization.basis: cần own-system, client-system-written-consent, third-party-product hoặc unknown"]
    if basis == "own-system" and not text("granted_by"):
        out.append("authorization.granted_by: thiếu người chịu trách nhiệm về hệ thống")
    elif basis == "client-system-written-consent":
        for key, label in (("granted_by", "người cấp phép (tên, chức vụ)"), ("scope", "phạm vi được phép (URL, vai trò, tài khoản, môi trường)"), ("reference", "nơi lưu văn bản xác nhận")):
            if not text(key):
                out.append(f"authorization.{key}: thiếu {label}")
        try:
            datetime.date.fromisoformat(str(auth.get("date", "")))
        except ValueError:
            out.append("authorization.date: cần ngày xác nhận dạng YYYY-MM-DD")
        if auth.get("automated_capture") is not True:
            out.append("authorization.automated_capture: chưa ghi khách cho phép dùng công cụ tự động (REA)")
    elif basis == "third-party-product" and not text("legal_review"):
        out.append("authorization.legal_review: sản phẩm bên thứ ba chưa có ý kiến pháp lý; chỉ khảo sát để hiểu, không viết đặc tả clone")
    elif basis == "unknown":
        out.append(f"authorization.basis: chưa rõ căn cứ; dừng và hỏi người chịu trách nhiệm trước khi thu thêm Evidence ({GUIDE})")
    return out


authorization_warnings = _authorization_warnings  # shared with rea_info_check.py


def check(manifest_path: Path) -> tuple[list[str], list[str]]:
    """(errors, warnings). Errors mean the evidence does not cover the declared scope; warnings do not fail the audit."""
    warnings: list[str] = []
    errors = _audit(manifest_path, warnings)
    return errors, warnings


def audit(manifest_path: Path) -> list[str]:
    """Return actionable errors. An empty list means the declared scope is covered."""
    return check(manifest_path)[0]


def _audit(manifest_path: Path, warnings: list[str]) -> list[str]:
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [f"MANIFEST: không đọc được JSON: {exc}"]
    if not isinstance(data, dict):
        return ["MANIFEST: gốc JSON phải là object"]

    errors: list[str] = []
    if data.get("schema_version") != 1:
        errors.append("schema_version: cần bằng 1")
    target = data.get("target")
    if not isinstance(target, dict) or not isinstance(target.get("kind"), str) or target["kind"] not in KINDS:
        errors.append("target.kind: cần web, electron, android hoặc desktop")
    elif not all(isinstance(target.get(k), str) and target[k].strip() for k in ("name", "entry")):
        errors.append("target: cần name và entry không rỗng")

    expected_slots: set[tuple[str, str, str]] = set()
    scope = target.get("scope") if isinstance(target, dict) else None
    if not isinstance(scope, list) or not scope:
        errors.append("target.scope: cần danh sách màn hình/vai trò/trạng thái dự kiến")
    else:
        for i, item in enumerate(scope):
            loc = f"target.scope[{i}]"
            if not isinstance(item, dict):
                errors.append(f"{loc}: cần object")
                continue
            screen, role, states = item.get("screen"), item.get("role"), item.get("states")
            if not isinstance(screen, str) or not SCREEN_ID.fullmatch(screen) or not isinstance(role, str) or not role.strip():
                errors.append(f"{loc}: cần screen dạng SCR-01 và role")
                continue
            if not isinstance(states, list) or not states or any(not isinstance(s, str) or not s.strip() for s in states):
                errors.append(f"{loc}.states: cần danh sách trạng thái không rỗng")
                continue
            for state in states:
                slot = (screen, role, state)
                if slot in expected_slots:
                    errors.append(f"{loc}: trùng phạm vi {slot}")
                expected_slots.add(slot)

    sources = data.get("sources")
    coverage = data.get("coverage")
    claims = data.get("claims")
    for label, rows in (("sources", sources), ("coverage", coverage), ("claims", claims)):
        if not isinstance(rows, list) or not rows:
            errors.append(f"{label}: cần mảng không rỗng")
    if errors and any(not isinstance(rows, list) for rows in (sources, coverage, claims)):
        return errors

    source_map: dict[str, dict] = {}
    for i, row in enumerate(sources or []):
        loc = f"sources[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{loc}: cần object")
            continue
        sid = row.get("id")
        if not isinstance(sid, str) or not SOURCE_ID.fullmatch(sid):
            errors.append(f"{loc}.id: cần dạng SRC-01")
            continue
        if sid in source_map:
            errors.append(f"{loc}.id: trùng {sid}")
        source_map[sid] = row
        if not isinstance(row.get("kind"), str) or row["kind"] not in {"rea", "ui", "document", "stakeholder"}:
            errors.append(f"{sid}.kind: cần rea, ui, document hoặc stakeholder")
        source_path = row.get("path")
        if not isinstance(source_path, str) or not source_path.strip():
            errors.append(f"{sid}.path: cần đường dẫn bằng chứng")
        else:
            file_path = Path(source_path)
            if not file_path.is_absolute():
                file_path = manifest_path.parent / file_path
            if not file_path.is_file():
                errors.append(f"{sid}.path: không tìm thấy file {source_path}")
            elif file_path.stat().st_size == 0:
                errors.append(f"{sid}.path: file rỗng {source_path}")
            else:
                _check_source_content(sid, row, file_path, errors, warnings)
                if not file_path.resolve().is_relative_to(manifest_path.parent.resolve()):
                    warnings.append(f"{sid}.path: file nằm ngoài thư mục chứa manifest; bản bàn giao sẽ thiếu file này")
                expected = row.get("sha256")
                if expected is not None:
                    if not isinstance(expected, str) or not SHA256.fullmatch(expected):
                        errors.append(f"{sid}.sha256: cần 64 ký tự hex")
                    else:
                        with file_path.open("rb") as source_file:
                            actual = hashlib.file_digest(source_file, "sha256").hexdigest()
                        if actual.lower() != expected.lower():
                            errors.append(f"{sid}.sha256: file đã đổi so với digest ghi trong manifest")
        if row.get("kind") == "rea" and (not isinstance(row.get("evidence_id"), str) or not row["evidence_id"].strip()):
            errors.append(f"{sid}.evidence_id: thiếu mã Evidence của REA")
        artifacts = row.get("artifacts")
        if not isinstance(artifacts, list) or not artifacts or any(not isinstance(a, str) or a not in ARTIFACTS for a in artifacts):
            errors.append(f"{sid}.artifacts: cần danh sách loại artifact hợp lệ")

    seen_coverage: set[str] = set()
    seen_slots: set[tuple[str, str, str]] = set()
    for i, row in enumerate(coverage or []):
        loc = f"coverage[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{loc}: cần object")
            continue
        cid = row.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"{loc}.id: cần mã coverage")
        elif cid in seen_coverage:
            errors.append(f"{loc}.id: trùng {cid}")
        else:
            seen_coverage.add(cid)
        screen, role, state = (row.get(k) for k in ("screen", "role", "state"))
        if not isinstance(screen, str) or not SCREEN_ID.fullmatch(screen):
            errors.append(f"{loc}.screen: cần dạng SCR-01")
        if not isinstance(role, str) or not role.strip() or not isinstance(state, str) or not state.strip():
            errors.append(f"{loc}: cần role và state không rỗng")
        if all(isinstance(x, str) and x for x in (screen, role, state)):
            slot = (screen, role, state)
            if slot in seen_slots:
                errors.append(f"{loc}: trùng màn hình/vai trò/trạng thái {slot}")
            seen_slots.add(slot)
        required = row.get("required_artifacts")
        if not isinstance(required, list) or not required or any(not isinstance(a, str) or a not in ARTIFACTS for a in required):
            errors.append(f"{loc}.required_artifacts: cần danh sách artifact hợp lệ")
            required = []
        refs = row.get("source_ids")
        if not isinstance(refs, list) or not refs:
            errors.append(f"{loc}.source_ids: chưa có bằng chứng cho trạng thái trong phạm vi")
            refs = []
        available: set[str] = set()
        for ref in refs:
            if not isinstance(ref, str) or ref not in source_map:
                errors.append(f"{loc}.source_ids: không có nguồn {ref}")
            elif isinstance(source_map[ref].get("artifacts"), list):
                available.update(a for a in source_map[ref]["artifacts"] if isinstance(a, str) and a in ARTIFACTS)
        for missing in sorted(set(required) - available):
            errors.append(f"{loc}: thiếu artifact {missing} cho {screen}/{role}/{state}")

    for slot in sorted(expected_slots - seen_slots):
        errors.append(f"coverage: chưa có trạng thái trong phạm vi {slot}")
    for slot in sorted(seen_slots - expected_slots):
        errors.append(f"coverage: trạng thái ngoài phạm vi đã khai báo {slot}")

    seen_claims: set[str] = set()
    for i, row in enumerate(claims or []):
        loc = f"claims[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{loc}: cần object")
            continue
        cid = row.get("id")
        if not isinstance(cid, str) or not CLAIM_ID.fullmatch(cid):
            errors.append(f"{loc}.id: cần dạng OBS-01")
        elif cid in seen_claims:
            errors.append(f"{loc}.id: trùng {cid}")
        else:
            seen_claims.add(cid)
        if not isinstance(row.get("statement"), str) or not row["statement"].strip():
            errors.append(f"{loc}.statement: không được rỗng")
        status = row.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"{loc}.status: cần observed, inferred, unverified hoặc confirmed")
        refs = row.get("source_ids")
        if not isinstance(refs, list):
            errors.append(f"{loc}.source_ids: cần mảng")
            refs = []
        if isinstance(status, str) and status in {"observed", "inferred", "confirmed"} and not refs:
            errors.append(f"{loc}: nhận định {status} cần nguồn")
        for ref in refs:
            if not isinstance(ref, str) or ref not in source_map:
                errors.append(f"{loc}.source_ids: không có nguồn {ref}")
        if status == "confirmed" and (not isinstance(row.get("confirmed_by"), str) or not row["confirmed_by"].strip()):
            errors.append(f"{loc}.confirmed_by: cần người xác nhận quyết định")
        if status == "unverified" and (not isinstance(row.get("question_owner"), str) or not row["question_owner"].strip()):
            errors.append(f"{loc}.question_owner: cần người xử lý câu hỏi mở")
    warnings.extend(_authorization_warnings(data.get("authorization")))
    warnings.extend(_credential_warnings(data))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="reconstruction-manifest.json")
    parser.add_argument("--json", action="store_true", help="In kết quả dạng JSON")
    parser.add_argument("--strict", action="store_true", help="Cảnh báo (kể cả căn cứ được phép khảo sát) cũng làm mã thoát 1")
    args = parser.parse_args(argv)
    errors, warnings = check(args.manifest)
    failed = bool(errors) or (args.strict and bool(warnings))
    if args.json:
        print(json.dumps({"ok": not failed, "errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        if errors:
            print("FAIL: " + "\nFAIL: ".join(errors))
        else:
            print("PASS: manifest đủ bằng chứng đã khai báo")
        for warning in warnings:
            print(f"WARN: {warning}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
