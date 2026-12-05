# Dùng AI vẽ Diagram: Ba rắc rối thực tế và cách phân loại sơ đồ

Vẽ sơ đồ (diagram) tốn nhiều thời gian căn chỉnh bố cục. Tuy nhiên, nếu giao mọi loại sơ đồ nghiệp vụ cho AI vẽ hộ, BA thường mất công sửa lại nhiều hơn cả tự vẽ từ đầu. Hiệu quả thực tế phụ thuộc vào việc chọn đúng loại sơ đồ phù hợp với điểm mạnh của AI.

## 1. Ba rắc rối lớn nhất khi giao AI vẽ sơ đồ

### 1.1. Sai lệch mức độ chi tiết trong cùng một sơ đồ

Nguyên tắc cơ bản của sơ đồ hệ thống là mọi khối trên cùng bản vẽ phải ở cùng một cấp độ chi tiết (tổng quan giữa các phòng ban thì đồng đều ở mức tổng quan; luồng chức năng chi tiết thì đồng đều ở mức chi tiết).

AI thường mất kiểm soát độ sâu trong cùng một sơ đồ:

- Chẻ quá nhỏ các bước thủ tục quen thuộc (mở màn hình, nhập email, kiểm tra ký tự `@`, kiểm tra mật khẩu 8 ký tự, hiện vòng xoay tải), chiếm nửa trang vẽ.
- Khái quát hóa quá mức phần lõi nghiệp vụ phức tạp (như tính chiết khấu bậc thang và kiểm tra công nợ chéo giữa các chi nhánh) thành một hộp chung chung kiểu `[Hệ thống xử lý đơn hàng và cập nhật dữ liệu]`.
- Trộn lẫn tầng mô tả: đang vẽ thao tác nghiệp vụ lại chen khối kỹ thuật mức mã nguồn (`[Phân tích cú pháp JSON]`, `[Trả về mã lỗi HTTP 400]`) rồi nhảy sang khối vĩ mô (`[Bộ phận kế toán hoàn tất đối soát]`).

### 1.2. Khó chỉnh sửa cục bộ khi yêu cầu thay đổi

Trong dự án thực tế, sơ đồ luôn thay đổi qua nhiều vòng review với khách hàng và đội kỹ thuật. AI thường sinh sơ đồ qua mã văn bản (Mermaid, PlantUML) hoặc XML, nơi thuật toán tự động quyết định tọa độ hộp và đường nối.

Khi sơ đồ lên 20–30 khối, chỉ cần xóa vài ô thừa hoặc chèn một nhánh mới, bộ dàn trang tự động có thể xáo trộn toàn bộ bố cục đang quen mắt. Nếu yêu cầu AI sửa một đoạn bằng prompt ("giữ nguyên đoạn đầu, chỉ vẽ chi tiết đoạn xử lý đơn hàng"), lượt sinh sau dễ thay đổi cấu trúc các đoạn khác ngoài ý muốn. (Trường hợp BA quen chỉnh trực tiếp mã Mermaid cho sơ đồ gọn sẽ ít gặp vướng mắc này hơn.)

### 1.3. Bố cục phân làn (Swimlane) kém ổn định

Sơ đồ phân làn (Activity Diagram hoặc BPMN) rất cần thiết để làm rõ trách nhiệm bàn giao giữa các vai trò (Khách hàng, Vận hành, Hệ thống, Đối tác). Tuy nhiên, công cụ vẽ bằng mã văn bản xử lý Swimlane rất hạn chế:

- **Mermaid Flowchart:** Không có cột phân làn cố định mà chỉ gom khối bằng `subgraph`. Khi quy trình có vòng lặp qua lại giữa nhiều bên, các khung bị kéo lệch, lồng nhau và mũi tên cắt chéo mặt chữ.
- **PlantUML:** Có cú pháp chia cột Swimlane nhưng khi nhiều nhánh rẽ hoặc nhãn dài rất dễ tràn khung và đường nối vòng vèo, khó đưa thẳng vào tài liệu bàn giao.
- **Sinh trực tiếp file `.bpmn` XML bằng LLM:** Mô hình ngôn ngữ có thể viết đúng thẻ logic nhưng tính tọa độ `(x, y)` kém, làm các khối trôi khỏi đường biên lane hoặc chồng đè. Ngay cả các công cụ AI chuyên biệt cho BPMN (Camunda Copilot, Just Flow It, BPMN AI) vẫn thường phải kéo sửa tay khi có vòng lặp trả ngược phức tạp.

## 2. Phân loại: Sơ đồ nào giao AI, sơ đồ nào nên tự vẽ?

### Nhóm 1: Giao cho AI vẽ hiệu quả

Đặc điểm chung là khung hình học cố định theo quy tắc chuẩn, ít phụ thuộc sắp xếp không gian 2 chiều phức tạp:

1. **Sequence Diagram (Sơ đồ tuần tự kỹ thuật / API):** Các thành phần (Client, Backend API, Database, Payment Gateway) được khóa thành cột dọc cố định, mũi tên chạy ngang theo trục thời gian từ trên xuống. Sinh bằng Mermaid rất sạch; chèn thêm nhánh lỗi hay kiểm tra token ở giữa không làm vỡ khung.
2. **ERD (Sơ đồ quan hệ thực thể) mức dựng khung:** Khi đã có schema SQL, Prisma hoặc DBML, AI chuyển sang sơ đồ ERD hiển thị quan hệ khóa chính và khóa ngoại rất nhanh và chính xác.
3. **Flowchart ngắn ở bước brainstorming:** Sơ đồ phẳng khoảng 5–10 khối không chia làn giúp cả nhóm thống nhất hướng đi ban đầu trong vài giây trước khi phân tích chi tiết.

### Nhóm 2: Nên tự vẽ và tự chỉnh sửa trên công cụ chuyên dụng

Sử dụng công cụ kéo thả chuyên dụng (Draw.io, Camunda Modeler, Miro, Visio) cho các loại sơ đồ sau:

1. **Swimlane / BPMN mô tả luồng nghiệp vụ chi tiết:** Tài liệu gốc để Dev lập trình và QA viết test case. Tự vẽ giúp làm chủ đồng đều độ sâu thông tin (gom gọn bước phụ, mở chi tiết phần lõi nghiệp vụ) và sửa cục bộ trong chưa đầy một phút mà không xô lệch phần còn lại.
2. **Sơ đồ kiến trúc tổng thể hoặc luồng trải nghiệm lớn để trình bày khách hàng:** Cần sắp xếp có chủ đích về vị trí trọng tâm, màu nhấn điểm nghẽn và khoảng trống thị giác để người đọc nắm nhanh ý chính.

## 3. Cách kết hợp AI khi tự vẽ Swimlane / BPMN

Thay vì ép AI vẽ trực tiếp hình khó sửa, chuyển AI sang vai trò chuẩn bị nội dung và rà soát logic:

- **Trước khi vẽ:** Mô tả bài toán để AI liệt kê dạng văn bản toàn bộ các bước xử lý và các trường hợp ngoại lệ (edge cases) ở từng bước. Sửa và cân bằng độ chi tiết trên danh sách văn bản nhanh hơn sửa trên hình vẽ, sau đó mới đưa lên công cụ vẽ vào từng làn.
- **Sau khi vẽ xong:** Xuất sơ đồ thành ảnh (hoặc mô tả lại luồng) rồi yêu cầu AI đóng vai kỹ sư kiểm thử soi lỗ hổng logic: hình thoi điều kiện nào thiếu nhánh Sai, bước nào ở làn Hệ thống dùng dữ liệu mà làn Người dùng phía trên chưa cung cấp. Khi AI chỉ ra điểm khuyết, BA trực tiếp sửa trên file vẽ gốc.
