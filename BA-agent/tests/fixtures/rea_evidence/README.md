# Evidence thật của REA, dùng làm dữ liệu kiểm thử

`browser-capture-login.json` là file Evidence do REA 7.0.0 (Node 24.22.1) lưu bằng `--evidence_output`, khi chạy
`scenario-login.json` trên `login-page.html` phục vụ ở `http://127.0.0.1:8765/`. Tài khoản `qa.lan` và mật khẩu đi vào
kịch bản qua biến môi trường `REA_FIXTURE_USER`, `REA_FIXTURE_PASS` (khai báo `secrets`); file Evidence chỉ giữ
`[REDACTED:user]`, không giữ giá trị thật. `summary-login.json` là bản tóm tắt REA in ra màn hình: mã `evidence_id` trong
đó là của phép chiếu, khác mã của bản ghi trong file Evidence.

Không sửa file Evidence bằng tay: `evidence_id` là mã băm của nội dung, sửa một ký tự là test kiểm nội dung báo lỗi.
Dùng các file này để kiểm `scripts/reconstruction_audit.py`; muốn tạo lại, xem `integrations/REA-DIAGRAM-DESIGN.md`.
