# TÍCH HỢP REA VÀ DIAGRAM-DESIGN

Tài liệu vận hành cho `BA-agent`. Luật nghiệp vụ nằm ở `../BA-document-rule/core/product-reconstruction-guide.md` và `../so_do.md` mục 14.2.

Trong Codex, chọn `BA-agent/` làm thư mục làm việc, mở phiên mới và gọi `$ba-rea <URL hoặc đường dẫn ứng dụng> [phạm vi]` hoặc `$ba-diagram <file sơ đồ> [mục đích]`. Hai skill cục bộ nằm trong `BA-agent/.agents/skills/`. Đây là lệnh trong chat; các lệnh `python` và `rea` ở dưới chạy trong terminal.

## 1. Kiểm tra máy

Từ gốc workspace chạy:

```text
python BA-agent/scripts/integration_doctor.py
```

Script tự tìm `tool/` theo vị trí của nó nên chạy từ thư mục nào cũng được; truyền `--diagram-skill <thư-mục>` khi skill nằm chỗ khác.

REA cần Node.js đúng phiên bản (REA tự thoát mã 1 khi Node không đạt `engines` trong `package.json`) và một cách gọi: lệnh `rea` đã cài, hoặc `npx rea-agents <lệnh>` (doctor báo `NPX`). Thư mục `tool/rea` là mã nguồn; riêng việc có thư mục này không tạo ra lệnh `rea`. Cài/đăng ký bằng hướng dẫn `tool/rea/docs/getting-started/installation.md`, hoặc dùng phiên bản REA đã cài. Chạy `rea doctor` sau khi cài (báo `healthy: false` khi chưa cấu hình Ghidra hoặc IDA là bình thường: khảo sát web không dùng chúng). Máy chưa đủ phiên bản Node thì cài bản đạt yêu cầu từ nodejs.org (đối chiếu SHA-256 với `SHASUMS256.txt` cùng thư mục tải) và gọi nó bằng đường dẫn đầy đủ; không cần gỡ bản đang dùng. Playwright (Python) chỉ cần khi xuất PNG bằng `export_png.py` của diagram-design; doctor báo `OPTIONAL` nếu chưa có. Diagram-design là skill; cho agent đọc `tool/diagram-design/skills/diagram-design/SKILL.md` hoặc bản skill đã cài. Khi tạo sơ đồ đầu tiên, làm bước chọn style guide/profile theo skill.

## 2. Khảo sát website

Trước bước 1, người yêu cầu điền `rea-info.md` (mẫu `../BA-document-rule/templates/rea-info-template.md`, lưu cạnh hồ sơ, đã nằm trong `.gitignore`): link web hoặc đường dẫn ứng dụng, căn cứ được phép khảo sát (`../BA-document-rule/core/product-reconstruction-guide.md` mục 1) và tài khoản nếu phải đăng nhập. Có URL và tài khoản chưa đủ: cần biết ai cấp quyền, phạm vi nào, và có cho dùng công cụ tự động không. Audit chỉ cảnh báo khi thiếu, nên bản giao phải nêu cảnh báo còn mở.

```text
python BA-agent/scripts/rea_info_check.py <rea-info.md>                      # kiểm tra file, không in mật khẩu
python BA-agent/scripts/rea_info_check.py <rea-info.md> --json               # đọc cho agent; trường environment_variables là tên biến cho kịch bản
python BA-agent/scripts/rea_info_check.py <rea-info.md> --manifest-authorization   # khối authorization để dán vào manifest
python BA-agent/scripts/rea_info_check.py <rea-info.md> --run -- <lệnh REA ...>    # đặt biến tài khoản cho đúng lệnh đó
```

Mỗi tài khoản thành hai biến `REA_<VAI_TRO>_USER` và `REA_<VAI_TRO>_PASSWORD` (vai trò bỏ dấu, viết hoa; mật khẩu dạng `env:TÊN_BIẾN` thì lấy từ biến đó). Kịch bản khai báo chúng trong `secrets` và dùng `{"source": "secret", "secret_id": ...}` ở bước `fill`; Evidence chỉ giữ `[REDACTED:<secret_id>]`. Cách này tránh để mật khẩu vào kịch bản, dòng lệnh, nhật ký của agent hay hồ sơ.

1. Khai báo URL, vai trò, màn hình, trạng thái và luồng trong `product-reconstruction-dossier.md`.
2. Viết một kịch bản REA cho mỗi luồng; lấy selector từ accessibility/DOM đã quan sát. Chọn artifact theo câu hỏi đang cần trả lời. Mẫu hợp lệ và ý nghĩa từng trường nằm trong `tool/rea/docs/guides/web/browser-scenario-contract.md`.
3. Kiểm tra kịch bản: `rea validate-browser-scenario <scenario.json> --json`.
4. Thu và lưu Evidence đầy đủ: `rea capture-browser-scenario <scenario.json> --detail summary --evidence_output <evidence.json> --json`. Giữ file Evidence và kết quả tóm tắt cạnh nhau; không dựa vào summary để kết luận phần chưa thu. `evidence_id` khai trong manifest là mã của bản ghi trong file Evidence (`records[].evidence_id`), không phải mã `summary.evidence_id` trong bản tóm tắt: hai mã khác nhau và audit từ chối mã của bản tóm tắt.
5. Khi cần giải thích route hoặc hành vi từ mã đã tải, dùng `export-web-scripts` và `analyze-javascript-application` theo hướng dẫn REA. Bundle chỉ cho biết ứng viên tĩnh; đối chiếu bằng luồng UI.
6. Điền `reconstruction-manifest.json`, tính SHA-256 của file Evidence bằng công cụ hệ điều hành hoặc Python, rồi chạy `reconstruction_audit.py`. Audit mở từng file nguồn: file REA phải là JSON Evidence chứa `evidence_id` đã khai (`--strict` coi cả cảnh báo là lỗi).

Đối với nhiều trang, lập danh sách URL và trạng thái bằng thao tác trình duyệt có kiểm soát; REA phân tích từng trang hoặc kịch bản. Không dùng REA như crawler tự động toàn website.

## 3. Khảo sát ứng dụng

- **Electron/ASAR:** quan sát màn hình thật, sau đó `rea analyze-javascript-application <đường-dẫn-ASAR-hoặc-thư-mục> --detail summary --evidence_output <evidence.json> --json` để lấy graph, route và IPC ứng viên.
- **Android APK:** theo `tool/rea/docs/guides/android/android-analysis.md`; kết hợp manifest/resources với thao tác trên thiết bị.
- **Desktop khác:** chọn provider theo `tool/rea/docs/reference/supported-targets.md`; ghi giới hạn của host/provider. Trên Windows, luồng Ghidra hiện là thử nghiệm và chỉ đọc.

Với mọi loại ứng dụng, hồ sơ dùng chung cùng mã `SCR-xx`, `SRC-xx`, `OBS-xx`. Những thứ REA không quan sát được nằm trong câu hỏi mở, không tự điền vào yêu cầu đã duyệt.

## 4. Vẽ lại sơ đồ đã có

1. Chạy `python BA-agent/scripts/diagram_design_inventory.py BA-agent --json` để thấy các khối Mermaid và file `.bpmn`.
2. Với Mermaid, đưa đúng file và chỉ số khối `diagram` (bắt đầu từ 0) cho diagram-design; chọn kích thước, độ chi tiết và độc giả. Dòng `manual-redraw` trong inventory là cú pháp importer chưa hỗ trợ, cần đọc nội dung và vẽ lại thủ công. Ghi fidelity ledger từ kết quả import hoặc bản vẽ thủ công.
3. Với BPMN, giữ `.json`/`.bpmn` và ảnh xuất bởi `bpmn_tool.py` cho sơ đồ quy trình. Nếu cần hình tổng quan cho slide, vẽ hình diễn giải riêng và ghi liên kết về BPMN.
4. Chạy kiểm tra nguồn (`diagram_check.py` hoặc `bpmn_tool.py check`), kiểm tra HTML mới (`self_check.py`, `verify_geometry.py` trong skill), xem ảnh PNG ở kích thước dùng thật và rà lại nghĩa.

Không thay hàng loạt ảnh trong tài liệu chỉ vì bản mới đẹp hơn. Thay từng ảnh sau khi bảng fidelity và đối chiếu nghĩa đạt, rồi kiểm tra link và bản xuất Word.

## 5. Bàn giao từ khảo sát sang triển khai clone

Giao hồ sơ khảo sát, manifest, Evidence gốc, bản đặc tả từ curated templates, danh sách kịch bản đối chiếu và gap log. Bản dựng cần được kiểm bằng cùng vai trò, dữ liệu đầu vào, thao tác và trạng thái cuối đã quan sát. `reconstruction_audit.py` kiểm tra cấu trúc bằng chứng; BA và stakeholder vẫn rà phạm vi, quy tắc và sai khác được chấp nhận.

## 6. Phiên bản đã đối chiếu

`tool/` nằm trong `.gitignore`: hai thư mục bên trong là repo git riêng nên không đi theo repo này. Máy mới lấy lại đúng bản đã đối chiếu:

| Công cụ | Nguồn | Bản đã đối chiếu |
|---|---|---|
| REA | https://github.com/morluto/rea | 7.0.0, commit `ac8e9ec224` |
| diagram-design | https://github.com/cathrynlavery/diagram-design | commit `6496251` |

```text
git clone https://github.com/morluto/rea tool/rea
git -C tool/rea checkout ac8e9ec224
git clone https://github.com/cathrynlavery/diagram-design tool/diagram-design
git -C tool/diagram-design checkout 6496251
```

Lệnh, cờ, tên artifact và đường dẫn tài liệu trong file này được đối chiếu với hai bản trên.

REA 7.0.0 đã được chạy thật (gói npm `rea-agents@7.0.0`, Node 24.22.1, Chrome) trên một trang đăng nhập cục bộ: `validate-browser-scenario`, `capture-browser-scenario` đăng nhập qua `--run`, rồi `reconstruction_audit.py --strict` đạt. Evidence, kịch bản và trang thử nằm ở `BA-agent/tests/fixtures/rea_evidence/`. Với Node 24.13.0, REA từ chối chạy và thoát mã 1. Bản `latest` trên npm hiện là 7.1.0, chưa đối chiếu. Dùng bản khác thì chạy `rea doctor`, đọc lại hướng dẫn đi kèm và cập nhật bảng.
