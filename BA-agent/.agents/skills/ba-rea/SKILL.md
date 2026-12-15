---
name: ba-rea
description: Khảo sát một website hoặc ứng dụng hiện có bằng REA cho BA-agent, lưu Evidence, độ phủ màn hình và đặc tả tái dựng. Dùng khi người dùng gọi $ba-rea (Codex) hoặc /ba-rea (Claude Code), hoặc yêu cầu điều tra sản phẩm có sẵn; không dùng cho câu hỏi BA chung.
---

# BA + REA

Nhận cú pháp ngắn: `$ba-rea <đường dẫn rea-info.md> [phạm vi]` trong Codex, `/ba-rea <đường dẫn rea-info.md> [phạm vi]` trong Claude Code. Người dùng đưa thẳng URL hoặc đường dẫn ứng dụng thì vẫn làm bước 2: tạo `rea-info.md` từ mẫu cho họ điền.

Thư mục làm việc của skill là `BA-agent/`. Nếu agent được mở ở thư mục khác, xác định thư mục `BA-agent/` chứa skill này trước khi chạy lệnh.

1. Đọc `SKILL.md` để phân loại yêu cầu và giữ các Hard Gate tương ứng. Đọc `BA-document-rule/core/product-reconstruction-guide.md` và `integrations/REA-DIAGRAM-DESIGN.md`. Chỉ mở tài liệu REA cho đúng loại mục tiêu.
2. Cần một file `rea-info.md` (mẫu `BA-document-rule/templates/rea-info-template.md`) có link web hoặc đường dẫn ứng dụng, căn cứ được phép khảo sát và tài khoản nếu phải đăng nhập. Chưa có file thì đưa mẫu cho người dùng điền rồi dừng; không nhận mật khẩu qua chat. Đọc file bằng `python scripts/rea_info_check.py <rea-info.md> --json`, không mở trực tiếp (kết quả đã che mật khẩu), và sửa mọi lỗi nó báo. Chưa rõ phạm vi thì bắt đầu bằng điểm vào và danh mục màn hình/luồng quan sát được.
3. Căn cứ được phép khảo sát nằm ở mục 2 của `rea-info.md`; đối chiếu với mục 1 của guide trước khi thu bất kỳ Evidence nào. Nếu người dùng chỉ có URL và tài khoản, hỏi ai cấp, cho phép những gì, và có cho dùng công cụ tự động không. Chưa có căn cứ thì nói rõ rủi ro, hỏi người dùng có xác nhận chịu trách nhiệm không và ghi `unknown`; không tự coi là đã được phép. Sản phẩm của bên thứ ba: chỉ khảo sát để hiểu, không viết đặc tả clone khi chưa có ý kiến pháp lý.
4. Chạy `python scripts/integration_doctor.py` từ `BA-agent/`. Khi Node.js hoặc REA chưa sẵn sàng, báo đúng điều kiện thiếu; có thể lập kế hoạch khảo sát từ dữ liệu người dùng đã cung cấp nhưng không ghi đó là quan sát REA.
5. Tài khoản đi vào REA qua `secrets` của kịch bản, dùng biến `REA_<VAI_TRO>_USER` và `REA_<VAI_TRO>_PASSWORD` (tên chính xác nằm trong `environment_variables` của `rea_info_check.py --json`). Chạy lệnh REA qua `python scripts/rea_info_check.py <rea-info.md> --run -- <lệnh REA>` để biến chỉ tồn tại trong lệnh đó. Không viết mật khẩu vào kịch bản, tham số dòng lệnh, hồ sơ, manifest hay câu trả lời.
6. Với website, tạo kịch bản cho từng luồng, chạy `rea validate-browser-scenario`, rồi `rea capture-browser-scenario` và lưu Evidence đầy đủ bằng `--evidence_output`. `evidence_id` khai trong manifest là mã của bản ghi trong file Evidence (`records[].evidence_id`), không phải mã trong bản tóm tắt REA in ra màn hình. Với Electron/ASAR, dùng `rea analyze-javascript-application` và đối chiếu UI. Với Android hoặc desktop, chọn workflow/provider theo tài liệu REA tương ứng. Không coi ứng viên tĩnh là hành vi đã được xác nhận.
7. Tạo hồ sơ theo `BA-document-rule/templates/product-reconstruction-dossier.md`, gồm khối `reconstruction-manifest.json` lưu cạnh hồ sơ. Lấy khối `authorization` bằng `python scripts/rea_info_check.py <rea-info.md> --manifest-authorization`; hồ sơ và manifest chỉ ghi vai trò tài khoản, không ghi tên đăng nhập hay mật khẩu. Khai báo trước màn hình × vai trò × trạng thái thuộc phạm vi; mỗi nhận định trỏ tới nguồn và nêu giới hạn quan sát.
8. Chạy `python scripts/reconstruction_audit.py <reconstruction-manifest.json>`. Lỗi là bằng chứng thiếu hoặc không phải Evidence thật; cảnh báo `authorization` không chặn nhưng phải nêu trong bản giao. Dùng kết quả khảo sát để viết đặc tả clone hoặc kịch bản đối chiếu khi người dùng yêu cầu. Tài liệu BRD/SRS/Story/AC vẫn lấy từ `Curated templates/`.

Khi giao kết quả, nêu phần đã quan sát, phần suy luận, phần chưa kiểm chứng và đường dẫn hồ sơ/Evidence. REA không tự động thu hết mọi trang hoặc tạo một bản clone hoàn chỉnh.
