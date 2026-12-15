# KHẢO SÁT VÀ TÁI DỰNG SẢN PHẨM HIỆN CÓ

> Dùng cho yêu cầu tìm hiểu một website hoặc ứng dụng đang chạy để viết tài liệu BA, hướng dẫn sử dụng, hay đặc tả một bản tái dựng có phạm vi. Đây là bước khám phá As-Is của `SKILL.md`, không thay quyết định nghiệp vụ của stakeholder.

## 1. Quyền khảo sát

Làm trước khi thu bất kỳ Evidence nào. Người yêu cầu điền một file `rea-info.md` (mẫu `../templates/rea-info-template.md`) gồm link web hoặc đường dẫn ứng dụng, căn cứ dưới đây và tài khoản nếu phải đăng nhập; `scripts/rea_info_check.py` kiểm tra file và trích khối `authorization` cho manifest. Có URL và tài khoản chỉ cho thấy truy cập được, chưa cho thấy được phép khảo sát. REA gửi thao tác tự động lên hệ thống thật và có thể thu request, response, nên cần một căn cứ rõ ràng, ghi trong khối `authorization` của manifest.

| Căn cứ (`authorization.basis`) | Khi nào dùng | Cần ghi |
|---|---|---|
| `own-system` | Hệ thống của chính tổ chức hoặc dự án đang làm | Người chịu trách nhiệm về hệ thống (`granted_by`) |
| `client-system-written-consent` | Hệ thống của khách; khách nhờ lập tài liệu và có xác nhận bằng văn bản (email, phụ lục hợp đồng) | Người cấp phép (tên, chức vụ, `granted_by`), ngày (`date`), phạm vi (`scope`: URL, vai trò, tài khoản, môi trường), khách có cho dùng công cụ tự động không (`automated_capture`), nơi lưu văn bản (`reference`) |
| `third-party-product` | Sản phẩm của bên thứ ba, kể cả khi có tài khoản bình thường hoặc URL công khai | Chỉ khảo sát để hiểu sản phẩm. Không viết đặc tả clone khi chưa có ý kiến pháp lý (`legal_review`) |
| `unknown` | Chưa rõ ai cho phép | Dừng, hỏi người chịu trách nhiệm trước khi thu thêm |

- Ưu tiên môi trường staging hoặc test. Không dùng tài khoản mượn, dùng chung hoặc lấy không chính thức.
- Tài khoản dùng bình thường không thay cho sự cho phép: điều khoản dịch vụ thường cấm thu thập tự động và dịch ngược. Luật và hợp đồng khác nhau theo nơi và theo từng bên; với sản phẩm của bên thứ ba, hỏi pháp chế.
- Sao chép giao diện, mã hoặc tài nguyên được bảo hộ của sản phẩm khác là rủi ro riêng, dù việc khảo sát đã hợp lệ. Đặc tả bản dựng viết theo yêu cầu của người đặt hàng, không chép từng màn hình. `tool/rea/DISCLAIMER.md` nêu rõ REA không hỗ trợ việc sao chép phần mềm độc quyền.
- Dữ liệu cá nhân hoặc dữ liệu thật thấy trên màn hình không đưa vào hồ sơ bàn giao (mục 5).
- Tài khoản chỉ đi vào REA qua `secrets` của kịch bản (biến môi trường). Agent đọc `rea-info.md` bằng `rea_info_check.py --json`, không mở file, và chạy lệnh REA qua `rea_info_check.py <rea-info.md> --run -- <lệnh>`: mật khẩu không nằm trong kịch bản, dòng lệnh, hồ sơ, manifest hay câu trả lời. REA ghi `[REDACTED:<secret_id>]` thay cho giá trị trong file Evidence. `rea-info.md` nằm trong `.gitignore`.

`reconstruction_audit.py` chỉ cảnh báo khi thiếu căn cứ hoặc căn cứ chưa đủ trường, không chặn. Người chịu trách nhiệm quyết định có tiếp tục không; bản bàn giao nêu rõ cảnh báo nào còn mở.

## 2. Định tuyến

| Đầu vào | Cách khảo sát |
|---|---|
| Website đang chạy | Lập danh sách URL, vai trò và trạng thái bằng trình duyệt; dùng REA `capture_browser_scenario` cho từng luồng, `inspect_web_page` khi cần quan sát một trang đã mở. Ghi DOM, accessibility, screenshot và network theo câu hỏi đang cần trả lời. |
| Electron hoặc thư mục JavaScript/ASAR | Quan sát giao diện thực; dùng REA `analyze_javascript_application` để tìm cấu trúc, route, IPC và nguồn JavaScript. Kết quả tĩnh là ứng viên, cần đối chiếu với hành vi thực. |
| Android APK | Quan sát ứng dụng trên thiết bị hoặc ảnh được cung cấp; dùng luồng phân tích APK/manifest/resources của REA để bổ sung bằng chứng về màn hình và thành phần. |
| Ứng dụng desktop khác | Quan sát UI; dùng provider REA tương thích với hệ điều hành và định dạng tệp. Nếu provider không có hoặc không kiểm chứng được, giữ phần kỹ thuật ở trạng thái chưa biết. |

REA trả Evidence và giới hạn bao phủ; REA không tự đi hết mọi trang hay tạo một bản clone hoàn chỉnh. Với website lớn, dùng công cụ điều hướng trình duyệt để lập danh sách trang và chạy kịch bản REA có chọn lọc cho từng màn hình/trạng thái. Mỗi kịch bản phải ghi điểm bắt đầu, vai trò, hành động, điều kiện sẵn sàng và artifact cần thu. Chạy `rea validate-browser-scenario <file.json> --json` trước khi thu. Chọn `dom`/`accessibility` cho nội dung và validation, `screenshot` cho bố cục, `network` cho request/response; chỉ bật thu response body khi cần hiểu payload cụ thể và ghi đúng phạm vi dữ liệu đã thu. Với bảng có tìm kiếm, lọc hoặc phân trang, thu trạng thái trước và sau từng thao tác. Không kết luận một chức năng không tồn tại chỉ vì nó chưa xuất hiện trong mẫu thu.

## 3. Hồ sơ khảo sát

Dùng `templates/product-reconstruction-dossier.md` và một `reconstruction-manifest.json` theo cấu trúc ở đó. Tách ba lớp:

1. **Quan sát:** URL/màn hình, vai trò, trạng thái, thao tác, kết quả, mã Evidence hoặc tệp ảnh, thời gian và mức bao phủ.
2. **Suy luận:** route, API, quy tắc, dữ liệu hoặc kiến trúc suy ra từ quan sát. Ghi cách suy ra và giới hạn; không nâng thành Fact nghiệp vụ.
3. **Quyết định:** phạm vi clone, sai khác được chấp nhận, business rule và ưu tiên do người có trách nhiệm xác nhận. Ghi nguồn theo `evidence-source-gate.md`.

Mỗi trạng thái trong phạm vi có một dòng `coverage`. Mỗi nhận định có mã `OBS-*` và trỏ tới `source_ids`. Nguồn REA lưu bản Evidence hoặc bản xuất đầy đủ, mã Evidence, digest của file và thời điểm; nguồn ảnh/UI thủ công ghi đường dẫn và bối cảnh. Ảnh chụp riêng lẻ không chứng minh thao tác, quyền hay dữ liệu phía sau. Nếu cần tài liệu hướng dẫn, chuyển screen inventory và nguồn ảnh đã kiểm chứng sang `user-manual-generator/SKILL.md`.

Chạy `python BA-agent/scripts/reconstruction_audit.py <reconstruction-manifest.json>` trước khi viết đặc tả. Audit kiểm tra liên kết nguồn, độ phủ đã khai báo và file nguồn: file REA phải là JSON Evidence chứa `evidence_id` đã khai, ảnh phải là ảnh thật, file không rỗng. Nó cũng cảnh báo khi thiếu căn cứ khảo sát (mục 1). Nó không xác minh nghĩa của quan sát.

## 4. Từ khảo sát đến bản tái dựng

1. Chốt phạm vi theo màn hình, vai trò và luồng; liệt kê rõ trạng thái mặc định, rỗng, lỗi, thành công và khác biệt quyền nếu có.
2. Viết As-Is: screen inventory, navigation, luồng chính/ngoại lệ, dữ liệu hiển thị, validation và tích hợp quan sát được. Dùng `SCR-xx` cho màn hình và mã nguồn `SRC-xx` trong tài liệu BA.
3. Viết bản đặc tả theo lối L2/L3/L4 thích hợp của `SKILL.md`. Bốn tài liệu cốt lõi vẫn lấy từ `Curated templates/`; không chép JavaScript hoặc giao diện thành business rule khi chưa xác nhận.
4. Lập kịch bản đối chiếu cho bản dựng: cùng vai trò, dữ liệu đầu vào, chuỗi thao tác, trạng thái cuối và kích thước màn hình. So hành vi trước, rồi so ảnh; ghi sai khác động như thời gian, nội dung ngẫu nhiên và dữ liệu cá nhân để không đọc chúng thành lỗi bố cục.
5. Ghi mỗi khác biệt vào gap log với mã màn hình/luồng, bằng chứng gốc, bản dựng, mức ảnh hưởng và người quyết định. Chỉ đóng gap khi có kiểm tra lại.

## 5. Điểm dừng chất lượng

- Không gọi phạm vi đã khảo sát là “toàn bộ sản phẩm” khi còn route, vai trò hoặc trạng thái chưa đi qua.
- Không ghi một suy luận từ bundle JavaScript hoặc một request đơn lẻ thành quy tắc nghiệp vụ đã duyệt.
- Không đưa credential, cookie, token hoặc dữ liệu cá nhân thật vào hồ sơ bàn giao.
- Giữ bản Evidence gốc để truy vết; bảng tóm tắt không thay file gốc.
- Không bàn giao đặc tả clone khi cảnh báo `authorization` còn mở mà chưa ghi lý do và người quyết định.
- Trước khi chốt As-Is hoặc yêu cầu clone, áp dụng Hard Gate nguồn và trách nhiệm người thật trong `evidence-source-gate.md` và `human-accountability.md`.

## 6. Tài liệu REA cần mở theo mục tiêu

- `tool/rea/docs/guides/web/browser-scenario-contract.md`: kịch bản thao tác và artifact.
- `tool/rea/docs/guides/web/browser-observation.md`: quan sát CDP, screenshot, so sánh.
- `tool/rea/docs/guides/web/website-script-export.md`: xuất script đã thu để phân tích tĩnh.
- `tool/rea/docs/guides/javascript/javascript-artifact-reconstruction.md`: Electron/JavaScript/ASAR.
- `tool/rea/docs/guides/android/android-analysis.md`: APK.
- `tool/rea/docs/reference/supported-targets.md`: điều kiện theo hệ điều hành và provider.

Các đường dẫn trên tham chiếu bản REA trong workspace này. Khi dùng bản cài khác, mở tài liệu đi kèm đúng phiên bản đang chạy và kiểm tra `rea doctor` trước phiên khảo sát.
