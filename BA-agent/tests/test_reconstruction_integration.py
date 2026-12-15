"""Boundary checks for evidence coverage and editable-diagram inventory."""

import contextlib
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
BA_ROOT = SCRIPTS.parent
IMPORTER = BA_ROOT.parent / "tool" / "diagram-design" / "skills" / "diagram-design" / "scripts" / "mermaid_extract.py"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import diagram_design_inventory  # noqa: E402
import integration_doctor  # noqa: E402
import reconstruction_audit  # noqa: E402


class ManifestCase(unittest.TestCase):
    """A complete, valid manifest in a temp folder; subclasses break one thing at a time."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        evidence = self.root / "capture.json"
        # A small record sealed with REA's own id rule, so the content check passes unless a test breaks it.
        self.record = {
            "evidence_format": 2, "predicate_type": reconstruction_audit.BROWSER_CAPTURE, "operation": "capture_browser_scenario",
            "subject": {"identity": {"kind": "unknown"}}, "parameters": {"capture": {"at_end": ["dom", "screenshot"], "events": []}},
            "normalized_result": {"completeness": {"status": "complete"}, "steps": [{"artifacts": {"dom": {"state": "captured", "value": {}}, "screenshot": {"state": "captured", "value": {}}}}]},
        }
        self.record["evidence_id"] = self.evidence_id = reconstruction_audit.evidence_id_of(self.record)
        evidence.write_text(json.dumps(self.record), encoding="utf-8")
        digest = hashlib.sha256(evidence.read_bytes()).hexdigest()
        self.data = {
            "schema_version": 1,
            "target": {"kind": "web", "name": "Fixture", "entry": "https://example.test", "scope": [{"screen": "SCR-01", "role": "guest", "states": ["default"]}]},
            "sources": [{"id": "SRC-01", "kind": "rea", "path": "capture.json", "evidence_id": self.evidence_id, "artifacts": ["dom", "screenshot"], "sha256": digest}],
            "coverage": [{"id": "SCR-01-default-guest", "screen": "SCR-01", "role": "guest", "state": "default", "required_artifacts": ["dom", "screenshot"], "source_ids": ["SRC-01"]}],
            "claims": [{"id": "OBS-01", "statement": "Search results appear", "status": "observed", "source_ids": ["SRC-01"]}],
        }

    def check(self):
        path = self.root / "reconstruction-manifest.json"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        return reconstruction_audit.audit(path)


class ReconstructionAuditTests(ManifestCase):
    def test_complete_manifest_passes(self):
        self.assertEqual([], self.check())

    def test_missing_artifact_and_changed_capture_fail(self):
        self.data["sources"][0]["artifacts"] = ["dom"]
        (self.root / "capture.json").write_text("changed", encoding="utf-8")
        errors = self.check()
        self.assertTrue(any("thiếu artifact screenshot" in x for x in errors))
        self.assertTrue(any("file đã đổi" in x for x in errors))

    def test_confirmed_claim_needs_owner_and_source(self):
        self.data["claims"][0].update({"status": "confirmed", "source_ids": []})
        errors = self.check()
        self.assertTrue(any("cần nguồn" in x for x in errors))
        self.assertTrue(any("confirmed_by" in x for x in errors))

    def test_malformed_artifact_values_return_errors(self):
        self.data["sources"][0]["artifacts"] = [{"bad": "value"}]
        self.data["claims"][0]["status"] = {"bad": "value"}
        errors = self.check()
        self.assertTrue(any("artifacts" in x for x in errors))
        self.assertTrue(any("status" in x for x in errors))

    def test_planned_state_without_capture_fails(self):
        self.data["target"]["scope"][0]["states"].append("error")
        self.assertTrue(any("chưa có trạng thái trong phạm vi" in x for x in self.check()))


class EvidenceContentTests(ManifestCase):
    """The file behind a source has to be real Evidence, not just a file that exists."""

    def test_empty_unrelated_or_invented_evidence_fails(self):
        (self.root / "capture.json").write_text("", encoding="utf-8")
        self.data["sources"][0].pop("sha256")
        self.assertTrue(any("file rỗng" in x for x in self.check()))
        (self.root / "capture.json").write_text("xin chào", encoding="utf-8")
        self.assertTrue(any("không phải file JSON Evidence" in x for x in self.check()))
        (self.root / "capture.json").write_text('{"hello": "world"}', encoding="utf-8")
        self.assertTrue(any("không có `records`" in x for x in self.check()))
        (self.root / "capture.json").write_text('{"evidence_id": "ev_other"}', encoding="utf-8")
        self.assertTrue(any(f"{self.evidence_id} không có trong file" in x for x in self.check()))

    def test_bundle_records_are_searched_for_the_claimed_id(self):
        self.data["sources"][0].pop("sha256")
        (self.root / "capture.json").write_text(json.dumps({"records": [{"evidence_id": "ev_a"}, self.record]}), encoding="utf-8")
        self.assertEqual([], self.check())
        (self.root / "capture.json").write_text(json.dumps({"records": [{"evidence_id": "ev_a"}]}), encoding="utf-8")
        self.assertTrue(any("không có trong file" in x for x in self.check()))

    def test_very_large_evidence_is_searched_not_parsed(self):
        self.data["sources"][0].pop("sha256")
        (self.root / "capture.json").write_text(json.dumps(self.record), encoding="utf-8")
        original = reconstruction_audit.PARSE_LIMIT
        reconstruction_audit.PARSE_LIMIT = 5
        self.addCleanup(setattr, reconstruction_audit, "PARSE_LIMIT", original)
        path = self.root / "reconstruction-manifest.json"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        errors, warnings = reconstruction_audit.check(path)
        self.assertEqual([], errors)
        self.assertTrue(any("lớn hơn 64 MB" in w for w in warnings))
        self.data["sources"][0]["evidence_id"] = "ev_missing"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        self.assertTrue(any("không có trong file" in x for x in reconstruction_audit.check(path)[0]))

    def test_screenshot_source_must_be_a_real_image(self):
        (self.root / "shot.png").write_bytes(b"not an image")
        self.data["sources"].append({"id": "SRC-02", "kind": "ui", "path": "shot.png", "artifacts": ["screenshot"]})
        self.assertTrue(any("SRC-02.path" in x and "không phải ảnh" in x for x in self.check()))
        (self.root / "shot.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 8)
        self.assertEqual([], self.check())

    def test_source_outside_the_manifest_folder_is_a_warning(self):
        outside = self.root.parent / "outside-evidence.json"
        outside.write_text(json.dumps(self.record), encoding="utf-8")
        self.addCleanup(outside.unlink)
        self.data["sources"][0].update({"path": "../outside-evidence.json"})
        self.data["sources"][0].pop("sha256")
        path = self.root / "reconstruction-manifest.json"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        errors, warnings = reconstruction_audit.check(path)
        self.assertEqual([], errors)
        self.assertTrue(any("ngoài thư mục chứa manifest" in w for w in warnings))


class AuthorizationGateTests(ManifestCase):
    """The gate warns; it never turns an otherwise complete audit into a failure."""

    def warnings(self):
        path = self.root / "reconstruction-manifest.json"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        errors, warnings = reconstruction_audit.check(path)
        self.assertEqual([], errors)
        return warnings

    def test_missing_authorization_warns_but_passes(self):
        self.assertEqual([], self.check())
        self.assertTrue(any("chưa khai báo căn cứ được phép" in w for w in self.warnings()))

    def test_client_system_needs_a_named_person_scope_date_reference_and_tool_consent(self):
        self.data["authorization"] = {"basis": "client-system-written-consent"}
        found = " ".join(self.warnings())
        for key in ("granted_by", "scope", "reference", "date", "automated_capture"):
            self.assertIn(f"authorization.{key}", found)
        self.data["authorization"] = {
            "basis": "client-system-written-consent", "granted_by": "Nguyễn Văn A, Giám đốc CNTT", "date": "2026-12-15",
            "scope": "staging.example.test, vai trò admin và nhân viên, tài khoản test", "reference": "evidence/email-xac-nhan.pdf",
            "automated_capture": True,
        }
        self.assertEqual([], self.warnings())

    def test_third_party_product_warns_until_legal_review_is_recorded(self):
        self.data["authorization"] = {"basis": "third-party-product"}
        self.assertTrue(any("legal_review" in w and "không viết đặc tả clone" in w for w in self.warnings()))
        self.data["authorization"]["legal_review"] = "Ý kiến pháp chế ngày 10/12/2026, lưu ở evidence/legal.pdf"
        self.assertEqual([], self.warnings())

    def test_unknown_or_invalid_basis_warns(self):
        self.data["authorization"] = {"basis": "unknown"}
        self.assertTrue(any("chưa rõ căn cứ" in w for w in self.warnings()))
        self.data["authorization"] = {"basis": "có tài khoản rồi"}
        self.assertTrue(any("authorization.basis: cần" in w for w in self.warnings()))
        self.data["authorization"] = "ok"
        self.assertTrue(any("authorization: cần object" in w for w in self.warnings()))

    def test_exit_code_ignores_warnings_unless_strict(self):
        path = self.root / "reconstruction-manifest.json"
        path.write_text(json.dumps(self.data), encoding="utf-8")
        self.assertEqual(0, reconstruction_audit.main([str(path)]))
        self.assertEqual(1, reconstruction_audit.main([str(path), "--strict"]))
        self.data["authorization"] = {"basis": "own-system", "granted_by": "Trần Thị B, trưởng nhóm sản phẩm"}
        path.write_text(json.dumps(self.data), encoding="utf-8")
        self.assertEqual(0, reconstruction_audit.main([str(path), "--strict"]))


class DiagramInventoryTests(unittest.TestCase):
    def test_mermaid_blocks_and_bpmn_are_inventoried(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "flow.md").write_text("```mermaid\nflowchart LR\nA-->B\n```\n```mermaid\ngantt\n```\n", encoding="utf-8")
            (root / "process.bpmn").write_text("<definitions/>", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "fixture.md").write_text("```mermaid\nerDiagram\n```", encoding="utf-8")
            items = diagram_design_inventory.inventory(root)
            self.assertEqual(3, len(items))
            self.assertEqual({"flowchart", "gantt", "BPMN 2.0"}, {item["kind"] for item in items})
            self.assertEqual("manual-redraw", next(item["render_policy"] for item in items if item["kind"] == "gantt"))
            self.assertEqual(0, next(item["diagram"] for item in items if item["kind"] == "flowchart"))

    def test_examples_inside_other_fences_are_not_diagrams(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = (
                "````markdown\n```mermaid\nflowchart LR\n  EX1-->EX2\n```\n````\n\n"
                "~~~~text\n```mermaid\nflowchart LR\n  EX3-->EX4\n```\n~~~~\n\n"
                "~~~mermaid\nflowchart LR\n  REAL1-->REAL2\n~~~\n\n"
                "```mermaid\n---\ntitle: Có front-matter\n---\n%%{init: {}}%%\nsequenceDiagram\n  A->>B: x\n```\n"
            )
            (root / "d.md").write_text(doc, encoding="utf-8")
            items = diagram_design_inventory.inventory(root)
            self.assertEqual([(0, "flowchart"), (1, "sequenceDiagram")], [(i["diagram"], i["kind"]) for i in items])

    @unittest.skipUnless(IMPORTER.is_file(), "tool/diagram-design is not checked out")
    def test_inventory_and_importer_count_the_same_blocks(self):
        """`--diagram N` from the inventory must reach the block the inventory listed."""
        by_file: dict[str, int] = {}
        for item in diagram_design_inventory.inventory(BA_ROOT):
            if item["source_format"] == "mermaid":
                by_file[item["path"]] = by_file.get(item["path"], 0) + 1
        checked = 0
        for relative, expected in by_file.items():
            proc = subprocess.run([sys.executable, str(IMPORTER), str(BA_ROOT / relative), "--diagram", "0", "--json"], capture_output=True)
            if proc.returncode != 0:  # first block is gantt/journey, which the importer rejects by design
                continue
            checked += 1
            self.assertEqual(expected, json.loads(proc.stdout.decode("utf-8"))["diagrams_total"], relative)
        self.assertGreater(checked, 5)

    def test_nested_example_fixture_does_not_shift_the_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "d.md").write_text("````markdown\n```mermaid\nflowchart LR\nA-->B\n```\n````\n```mermaid\nerDiagram\n```\n", encoding="utf-8")
            items = diagram_design_inventory.inventory(root)
            self.assertEqual([(0, "erDiagram")], [(i["diagram"], i["kind"]) for i in items])


class RealEvidenceTests(unittest.TestCase):
    """Checks against a real file saved by REA 7.0.0 (`tests/fixtures/rea_evidence/`)."""

    FIXTURE = BA_ROOT / "tests" / "fixtures" / "rea_evidence"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.evidence = json.loads((self.FIXTURE / "browser-capture-login.json").read_text(encoding="utf-8"))
        self.record = self.evidence["records"][0]
        self.summary_id = json.loads((self.FIXTURE / "summary-login.json").read_text(encoding="utf-8"))["summary"]["evidence_id"]
        self.artifacts = ["dom", "accessibility", "url"]

    def manifest(self, evidence_id=None):
        return {
            "schema_version": 1,
            "target": {"kind": "web", "name": "Fixture", "entry": "http://127.0.0.1:8765/", "scope": [{"screen": "SCR-01", "role": "qa", "states": ["after-login"]}]},
            "authorization": {"basis": "own-system", "granted_by": "Người dựng fixture cục bộ"},
            "sources": [{"id": "SRC-01", "kind": "rea", "path": "evidence.json", "evidence_id": evidence_id or self.record["evidence_id"], "artifacts": self.artifacts}],
            "coverage": [{"id": "SCR-01-after-login", "screen": "SCR-01", "role": "qa", "state": "after-login", "required_artifacts": ["dom", "url"], "source_ids": ["SRC-01"]}],
            "claims": [{"id": "OBS-01", "statement": "Đăng nhập đúng thì hiện danh sách tài sản", "status": "observed", "source_ids": ["SRC-01"]}],
        }

    def audit(self, manifest=None):
        (self.root / "evidence.json").write_text(json.dumps(self.evidence, ensure_ascii=False), encoding="utf-8")
        path = self.root / "reconstruction-manifest.json"
        path.write_text(json.dumps(manifest or self.manifest(), ensure_ascii=False), encoding="utf-8")
        return reconstruction_audit.check(path)

    def reseal(self):
        """A consistent edit: give the changed record the id REA would give it."""
        self.record["evidence_id"] = reconstruction_audit.evidence_id_of(self.record)

    def test_real_capture_passes_clean(self):
        self.assertEqual(([], []), self.audit())
        self.assertEqual(self.record["evidence_id"], reconstruction_audit.evidence_id_of(self.record))

    def test_credentials_never_reach_the_saved_evidence(self):
        text = (self.FIXTURE / "browser-capture-login.json").read_text(encoding="utf-8")
        self.assertNotIn("Pa55-demo-ONLY", text)
        self.assertNotIn("qa.lan", text)
        self.assertIn("[REDACTED:user]", text)

    def test_artifact_not_captured_is_an_error(self):
        self.artifacts = ["dom", "url", "screenshot"]
        errors, _ = self.audit()
        self.assertTrue(any("khai screenshot nhưng Evidence không thu screenshot" in e for e in errors))

    def test_summary_id_is_refused_with_the_ids_the_file_holds(self):
        errors, _ = self.audit(self.manifest(evidence_id=self.summary_id))
        self.assertTrue(any("không có trong file" in e and self.record["evidence_id"] in e and "bản tóm tắt" in e for e in errors))

    def test_edited_content_no_longer_matches_its_id(self):
        self.record["normalized_result"]["steps"][-1]["artifacts"]["dom"]["value"]["text"] = "NỘI DUNG ĐÃ SỬA"
        errors, _ = self.audit()
        self.assertTrue(any("không khớp mã" in e for e in errors))

    def test_incomplete_capture_warns(self):
        self.record["normalized_result"]["completeness"]["status"] = "partial"
        self.reseal()
        errors, warnings = self.audit(self.manifest())
        self.assertEqual([], errors)
        self.assertTrue(any("chưa hoàn tất (status=partial" in w for w in warnings))

    def test_event_families_count_as_artifacts_only_when_recorded(self):
        self.artifacts = ["dom", "url", "console"]
        self.assertTrue(any("không thu console" in e for e in self.audit()[0]))
        self.record["parameters"]["capture"]["events"] = ["console"]
        self.reseal()
        self.assertEqual(([], []), self.audit(self.manifest()))

    def test_unknown_format_and_other_evidence_kinds_warn_instead_of_failing(self):
        self.record["evidence_format"] = 3
        self.reseal()
        errors, warnings = self.audit(self.manifest())
        self.assertEqual([], errors)
        self.assertTrue(any("evidence_format 3" in w for w in warnings))
        self.record["evidence_format"] = 2
        self.record["predicate_type"] = "rea.javascript-application-analysis"
        self.reseal()
        errors, warnings = self.audit(self.manifest())
        self.assertEqual([], errors)
        self.assertTrue(any("chưa được kiểm artifact" in w for w in warnings))

    def test_credentials_in_the_manifest_are_flagged(self):
        manifest = self.manifest()
        manifest["authorization"]["password"] = "Mat-khau-that"
        manifest["target"]["entry"] = "https://qa.lan:Mat-khau-that@staging.example.test/"
        warnings = self.audit(manifest)[1]
        self.assertTrue(any("authorization.password" in w and "credential" in w for w in warnings))
        self.assertTrue(any("target.entry" in w and "user:mật khẩu" in w for w in warnings))

    def test_canonical_json_matches_reas_own_serializer(self):
        # Expected values come from REA's serializeCanonicalValue (canonicalDigest.js), not from this script.
        cases = [
        ("[0, -0.0, 1, 1.0, 1.5, 100, 0.1, 0.30000000000000004, 12345.678, -1e-6, 1e-6, 1e-7, 1.5e-7, 5e-324]",
         "[0,0,1,1,1.5,100,0.1,0.30000000000000004,12345.678,-0.000001,0.000001,1e-7,1.5e-7,5e-324]"),
        ("[1e20, 1e21, 1e22, 1.5e21, 123456789012345680000, 12345678901234567890, 1.7976931348623157e308, 4.35, 0.000001234]",
         "[100000000000000000000,1e+21,1e+22,1.5e+21,123456789012345680000,12345678901234567000,1.7976931348623157e+308,4.35,0.000001234]"),
        ("[\"quote\\\" back\\\\ slash\", \"tab\\t nl\\n cr\\r bs\\b ff\\f\", \"\\u0000\\u001f\\u007f\", \"Tiếng Việt: đ ơ ư\", \"\\u2028\\u2029\"]",
         "[\"quote\\\" back\\\\ slash\",\"tab\\t nl\\n cr\\r bs\\b ff\\f\",\"\\u0000\\u001f\",\"Tiếng Việt: đ ơ ư\",\"  \"]"),
        ("[\"\\ud83d\\ude00 emoji\", \"lone \\ud800 high\", \"lone \\udc00 low\", \"pair \\ud83d\\ude00 then \\ud800\"]",
         "[\"😀 emoji\",\"lone \\ud800 high\",\"lone \\udc00 low\",\"pair 😀 then \\ud800\"]"),
        ("{\"b\": 1, \"a\": 2, \"B\": 3, \"é\": 4, \"\\ud83d\\ude00\": 5, \"\\uffff\": 6, \"\": 7, \"10\": 8, \"9\": 9}",
         "{\"\":7,\"10\":8,\"9\":9,\"B\":3,\"a\":2,\"b\":1,\"é\":4,\"😀\":5,\"￿\":6}"),
        ("{\"nested\": {\"z\": [1, {\"y\": null, \"x\": true}], \"a\": false}, \"empty\": {}, \"list\": []}",
         "{\"empty\":{},\"list\":[],\"nested\":{\"a\":false,\"z\":[1,{\"x\":true,\"y\":null}]}}"),
        ]
        for text, expected in cases:
            self.assertEqual(expected, reconstruction_audit.canonical_json(json.loads(text)), text)


class IntegrationDoctorTests(unittest.TestCase):
    def test_node_version_rule_matches_the_rea_engines_range(self):
        supported = ["v22.23.4", "v22.30.0", "v24.22.1", "v24.30.2", "v26.12.1", "v27.0.0"]
        unsupported = ["v22.23.3", "v22.0.0", "v23.5.0", "v24.13.0", "v24.22.0", "v25.9.0", "v26.12.0", "v20.11.1", "node", ""]
        for version in supported:
            self.assertTrue(integration_doctor.node_supported(version), version)
        for version in unsupported:
            self.assertFalse(integration_doctor.node_supported(version), version)

    def run_doctor(self, which, node_version="v24.22.1", skill_files=True):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            if skill_files:
                for name in integration_doctor.SKILL_FILES:
                    (skill / name).parent.mkdir(parents=True, exist_ok=True)
                    (skill / name).write_text("x", encoding="utf-8")
            done = subprocess.CompletedProcess([], 0, stdout=node_version + "\n")
            with mock.patch.object(integration_doctor.shutil, "which", side_effect=lambda name: which.get(name)), \
                    mock.patch.object(integration_doctor.subprocess, "run", return_value=done):
                statuses = {item["tool"]: item["status"] for item in integration_doctor.check(skill)}
                with contextlib.redirect_stdout(io.StringIO()):
                    return statuses, integration_doctor.main(["--diagram-skill", str(skill)])

    def test_installed_rea_command_passes(self):
        statuses, code = self.run_doctor({"node": "node", "rea": "rea", "npx": "npx"})
        self.assertEqual(("ok", "ok", "ok"), (statuses["node"], statuses["rea"], statuses["diagram-design"]))
        self.assertEqual(0, code)

    def test_npx_alone_is_enough_when_node_is_supported(self):
        statuses, code = self.run_doctor({"node": "node", "npx": "npx"})
        self.assertEqual("npx", statuses["rea"])
        self.assertEqual(0, code)

    def test_missing_rea_and_npx_fails(self):
        statuses, code = self.run_doctor({"node": "node"})
        self.assertEqual("missing", statuses["rea"])
        self.assertEqual(1, code)

    def test_unsupported_node_fails_even_with_rea_installed(self):
        statuses, code = self.run_doctor({"node": "node", "rea": "rea"}, node_version="v24.13.0")
        self.assertEqual("unsupported", statuses["node"])
        self.assertEqual(1, code)

    def test_incomplete_diagram_skill_fails_and_names_the_missing_file(self):
        statuses, code = self.run_doctor({"node": "node", "rea": "rea"}, skill_files=False)
        self.assertEqual("missing", statuses["diagram-design"])
        self.assertEqual(1, code)

    def test_playwright_is_optional(self):
        with mock.patch.object(integration_doctor.importlib.util, "find_spec", return_value=None):
            statuses, code = self.run_doctor({"node": "node", "rea": "rea"})
        self.assertEqual("optional", statuses["playwright"])
        self.assertEqual(0, code)

    def test_default_skill_path_does_not_depend_on_the_working_directory(self):
        self.assertTrue(integration_doctor.DEFAULT_DIAGRAM_SKILL.is_absolute())
        self.assertEqual(SCRIPTS.parent.parent / "tool" / "diagram-design" / "skills" / "diagram-design", integration_doctor.DEFAULT_DIAGRAM_SKILL)


if __name__ == "__main__":
    unittest.main()
