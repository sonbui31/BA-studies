# THÔNG TIN KHẢO SÁT BẰNG REA

> Người yêu cầu điền file này trước khi agent khảo sát một website hoặc ứng dụng bằng REA. Lưu cạnh hồ sơ khảo sát với tên `rea-info.md`. File có thể chứa mật khẩu nên `.gitignore` đã bỏ qua tên này: không commit, không dán vào tài liệu giao khách, không gửi qua kênh chung. Agent đọc file để biết mục tiêu, căn cứ được phép và tài khoản. Kiểm tra bằng `python BA-agent/scripts/rea_info_check.py <đường-dẫn>`.

## 1. Mục tiêu

| Trường | Giá trị |
|---|---|
| Tên sản phẩm | {{tên sản phẩm}} |
| Loại mục tiêu | {{web / electron / android / desktop}} |
| Link web hoặc đường dẫn ứng dụng | {{https://... hoặc đường dẫn thư mục, .asar, .apk}} |
| Môi trường | {{staging / test / production}} |
| Phạm vi cần khảo sát | {{màn hình, vai trò, luồng; hoặc "từ trang chủ"}} |
| Ngoài phạm vi | {{mục không khảo sát}} |

## 2. Căn cứ được phép khảo sát

Chọn một căn cứ theo `BA-document-rule/core/product-reconstruction-guide.md` mục 1. Có link và tài khoản chưa phải là được phép.

| Trường | Giá trị |
|---|---|
| Căn cứ | {{own-system / client-system-written-consent / third-party-product / unknown}} |
| Người cấp phép (tên, chức vụ) | {{họ tên, chức vụ}} |
| Ngày xác nhận | {{YYYY-MM-DD}} |
| Phạm vi được phép | {{URL, vai trò, tài khoản, môi trường}} |
| Cho dùng công cụ tự động (REA) | {{Có / Không}} |
| Nơi lưu văn bản xác nhận | {{đường dẫn file hoặc điều khoản hợp đồng}} |
| Ý kiến pháp lý (sản phẩm bên thứ ba) | {{nơi lưu ý kiến, hoặc để trống}} |

## 3. Tài khoản đăng nhập

Bỏ trống bảng này nếu mục tiêu không cần đăng nhập. Mỗi vai trò cần khảo sát một dòng. Ưu tiên tài khoản test và dữ liệu giả.

| Vai trò | Tên đăng nhập | Mật khẩu | Ghi chú |
|---|---|---|---|
| {{admin}} | {{tên đăng nhập}} | {{mật khẩu, hoặc env:TÊN_BIẾN nếu đã đặt sẵn trong môi trường}} | {{quyền, dữ liệu thử}} |

Agent chuyển tài khoản cho REA qua `secrets` (biến môi trường), nên mật khẩu không nằm trong kịch bản, file Evidence, hồ sơ hay manifest. Với `env:TÊN_BIẾN`, đặt biến trước khi chạy: `$env:REA_PW_ADMIN = "..."` (PowerShell) hoặc `export REA_PW_ADMIN=...` (bash).

## 4. Ghi chú thêm

{{bước đăng nhập đặc biệt (OTP, SSO), vùng không được thao tác (thanh toán, xóa dữ liệu), thời gian được phép khảo sát}}
