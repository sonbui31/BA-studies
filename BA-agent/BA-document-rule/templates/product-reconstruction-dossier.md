# HỒ SƠ KHẢO SÁT VÀ TÁI DỰNG SẢN PHẨM

> Tài liệu phụ cho một website hoặc ứng dụng có sẵn. Áp dụng `../core/product-reconstruction-guide.md` và Sổ nguồn. Mục tiêu, căn cứ và tài khoản lấy từ `rea-info.md` (mẫu `rea-info-template.md`); hồ sơ này chỉ ghi vai trò tài khoản, không ghi tên đăng nhập hay mật khẩu. Trạng thái khởi đầu: `[AI-Drafted]`.

| Trường | Giá trị |
|---|---|
| Sản phẩm / phiên bản | {{tên, phiên bản hoặc ngày quan sát}} |
| Loại mục tiêu | {{web / electron / android / desktop}} |
| Điểm vào | {{URL hoặc đường dẫn ứng dụng}} |
| Người chịu trách nhiệm | {{họ tên, vai trò}} |
| Phạm vi tái dựng | {{màn hình, vai trò, luồng}} |
| Ngoài phạm vi | {{mục đã loại trừ}} |
| Căn cứ được phép khảo sát | {{own-system / client-system-written-consent / third-party-product / unknown}} (guide mục 1) |
| Người cấp phép, ngày, văn bản | {{họ tên, chức vụ; ngày; nơi lưu xác nhận}} |
| Phạm vi được phép | {{URL, vai trò, tài khoản, môi trường; có cho dùng công cụ tự động không}} |
| Tier và lý do | {{Tier 1/2/3, lý do}} |
| Ngày khảo sát | {{ngày và múi giờ}} |

## 1. Sổ nguồn

| Mã nguồn | Loại | Đường dẫn hoặc Evidence ID | Trực tiếp / gián tiếp | Ngày | Giới hạn |
|---|---|---|---|---|---|
| SRC-01 | REA capture | {{đường dẫn và mã}} | Quan sát trực tiếp trong phạm vi capture | {{ngày}} | {{trạng thái/role chưa thấy}} |

## 2. Danh mục màn hình và độ phủ

| Mã | URL / màn hình | Vai trò | Trạng thái cần khảo sát | Kịch bản | Nguồn | Đã thấy? |
|---|---|---|---|---|---|---|
| SCR-01 | {{tên}} | {{vai trò}} | Default, Empty, Error, Success | {{kịch bản}} | SRC-01 | {{Có/Chưa}} |

## 3. Luồng thao tác

| Mã luồng | Điểm bắt đầu | Hành động và dữ liệu | Kết quả quan sát | Ngoại lệ | Nguồn |
|---|---|---|---|---|---|
| FLOW-01 | {{màn hình}} | {{các bước}} | {{kết quả}} | {{lỗi/nhánh}} | SRC-01 |

### 3.1. Chi tiết từng màn hình trong phạm vi

| Mã màn hình / trạng thái | Thành phần hoặc trường | Nhãn và giá trị hiển thị | Thao tác / validation | Điều hướng hoặc request quan sát được | Nguồn |
|---|---|---|---|---|---|
| SCR-01 / Default | {{thành phần}} | {{nội dung}} | {{hành vi}} | {{đích hoặc request}} | SRC-01 |

Với danh sách có phân trang, bộ lọc hoặc tìm kiếm, ghi dữ liệu đầu vào, số bản ghi nhìn thấy, hành vi khi rỗng/lỗi và cách chuyển trang. Với form, ghi trường bắt buộc, kiểu dữ liệu, thông báo validation và kết quả lưu/hủy. Không suy ra mọi giá trị có thể có từ một lần xem.

## 4. Dữ liệu, quy tắc và tích hợp quan sát được

| Mã nhận định | Nội dung | Loại: quan sát / suy luận / quyết định | Nguồn | Giới hạn hoặc người xác nhận |
|---|---|---|---|---|
| OBS-01 | {{nội dung}} | {{loại}} | SRC-01 | {{giới hạn}} |

## 5. Phạm vi clone và tiêu chí đối chiếu

| Mã | Màn hình / luồng | Hành vi phải khớp | Bố cục cần khớp | Sai khác được chấp nhận | AC/TC |
|---|---|---|---|---|---|
| CLONE-01 | {{mã}} | {{kết quả}} | {{ảnh tham chiếu}} | {{dữ liệu động}} | {{mã}} |

## 6. Gap log

| Mã | Màn hình / luồng | Bằng chứng gốc | Bằng chứng bản dựng | Sai khác | Mức ảnh hưởng | Người quyết định | Trạng thái |
|---|---|---|---|---|---|---|---|
| GAP-01 | {{mã}} | {{nguồn}} | {{nguồn}} | {{mô tả}} | {{mức}} | {{người}} | Mở |

## 7. Câu hỏi mở và phê duyệt

| Câu hỏi | Người cần xác nhận | Hạn | Trạng thái |
|---|---|---|---|
| {{câu hỏi}} | {{người}} | {{ngày}} | Mở |

Không ghi “đã chốt” khi nhận định trọng yếu còn thiếu nguồn trực tiếp hoặc người ký theo các Hard Gate của BA-agent.

### `reconstruction-manifest.json`

Lưu cạnh hồ sơ, dùng đường dẫn nguồn tương đối từ vị trí file manifest. `target.scope` khai báo trước mọi tổ hợp màn hình, vai trò và trạng thái cần khảo sát; `coverage` ghi bằng chứng cho từng tổ hợp đó. `required_artifacts` là loại dữ liệu cần để trả lời câu hỏi; `source_ids` là nguồn thực tế đã thu. Nguồn REA có `evidence_id`; ghi `sha256` nếu lưu file Evidence.

```json
{
  "schema_version": 1,
  "target": {"kind": "web", "name": "Ví dụ", "entry": "https://example.com", "scope": [{"screen": "SCR-01", "role": "guest", "states": ["default"]}]},
  "authorization": {"basis": "client-system-written-consent", "granted_by": "Nguyễn Văn A, Giám đốc CNTT", "date": "2026-12-15", "scope": "staging.example.com; vai trò guest và admin; tài khoản test", "automated_capture": true, "reference": "evidence/email-xac-nhan.pdf"},
  "sources": [
    {"id": "SRC-01", "kind": "rea", "path": "evidence/SCR-01-default.json", "evidence_id": "ev_example", "artifacts": ["dom", "accessibility", "screenshot"]}
  ],
  "coverage": [
    {"id": "SCR-01-default-guest", "screen": "SCR-01", "role": "guest", "state": "default", "required_artifacts": ["dom", "screenshot"], "source_ids": ["SRC-01"]}
  ],
  "claims": [
    {"id": "OBS-01", "statement": "Nút tìm kiếm mở danh sách kết quả", "status": "observed", "source_ids": ["SRC-01"]}
  ]
}
```

Ví dụ trên cần thay `path`, `evidence_id` và khối `authorization` bằng giá trị thực trước khi audit. Audit mở file ở `path` và tìm `evidence_id` đã khai trong `records` (hoặc ở gốc file nếu là một bản ghi), nên file rỗng, file không phải Evidence của REA hoặc mã tự đặt đều bị báo lỗi. Khối `authorization` theo mục 1 của guide; thiếu hoặc thiếu trường thì audit cảnh báo, không chặn. Có thể thêm `sha256` với 64 ký tự hex để phát hiện file Evidence bị đổi; audit không coi việc thiếu digest là xác thực Evidence.
