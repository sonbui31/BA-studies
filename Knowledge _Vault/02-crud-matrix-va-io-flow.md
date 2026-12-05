# CRUD Matrix và I/O Flow: Phân tích dữ liệu và logic xử lý hệ thống

Một User Story viết đủ câu chữ vẫn có thể thiếu thông tin để Developer triển khai. Ví dụ, với yêu cầu cho phép chỉnh sửa đơn hàng, BA cần làm rõ: ai có quyền sửa, đơn hàng ở trạng thái nào được sửa, đơn đã thanh toán xử lý ra sao và khi xóa đơn thì dữ liệu liên quan chịu ảnh hưởng gì.

Để kiểm soát vòng đời dữ liệu, quyền truy cập và luồng xử lý trước khi chuyển giao cho đội phát triển, IT Business Analyst sử dụng hai kỹ thuật bổ trợ cho nhau: **CRUD Matrix** và **I/O Flow**.

## 1. CRUD Matrix: Kiểm soát vòng đời và quyền thao tác dữ liệu

CRUD viết tắt của **Create (Tạo), Read (Đọc/Truy xuất), Update (Cập nhật), Delete (Xóa)**. CRUD Matrix thể hiện mối quan hệ giữa các chức năng hoặc vai trò người dùng với từng thực thể dữ liệu mà họ được phép tác động.

Khi xây dựng CRUD Matrix, BA cần trả lời 4 nhóm câu hỏi:

### 1.1. WHO — Ai được phép thao tác?

Xác định rõ từng vai trò cụ thể thay vì gọi chung là "người dùng" (ví dụ: Admin, nhân viên bán hàng, nhân viên kế toán, khách hàng).

Ví dụ trong hệ thống quản lý đơn hàng:

- **Nhân viên bán hàng:** Tạo đơn hàng và xem các đơn hàng mình phụ trách.
- **Nhân viên kế toán:** Xem thông tin thanh toán và cập nhật trạng thái thanh toán.
- **Admin:** Quản trị dữ liệu và phân quyền người dùng.

Tách rõ từng vai trò giúp xác định phạm vi truy cập và hạn chế thao tác vượt quyền.

### 1.2. WHAT — Những dữ liệu nào bị tác động?

Xác định các thực thể dữ liệu (Data Entities) liên quan, ví dụ trong hệ thống đơn hàng: `Customer`, `Order`, `Payment`, `Product`. Cần làm rõ mỗi chức năng đọc, tạo hay sửa dữ liệu nào, thay vì chỉ mô tả ở mức giao diện.

Câu hỏi kiểm tra: Nếu hệ thống lưu một loại dữ liệu nhưng không có chức năng nào sử dụng hay truy xuất, mục đích lưu trữ của dữ liệu đó là gì? Câu hỏi này giúp phát hiện yêu cầu thừa hoặc bị thiếu chức năng đọc/báo cáo.

### 1.3. HOW — Dữ liệu được thao tác như thế nào?

Làm rõ chi tiết 4 thao tác:

- **Create (Tạo mới):** Dữ liệu được tạo trong trường hợp nào, ai tạo, có điều kiện bắt buộc nào trước khi lưu?
- **Read (Truy xuất):** Vai trò nào được xem, xem toàn bộ hay chỉ một phần dữ liệu, hiển thị ở đâu?
- **Update (Cập nhật):** Ai có quyền sửa, những trường nào được phép đổi, điều kiện nghiệp vụ là gì, có cần lưu lịch sử chỉnh sửa không?
- **Delete (Xóa):** Xóa cứng khỏi hệ thống hay chỉ đổi trạng thái không còn hiệu lực (soft-delete), việc xóa có ảnh hưởng đến dữ liệu liên quan không?

Ví dụ: Với đơn hàng đã thanh toán, hệ thống có thể chặn xóa trực tiếp mà yêu cầu quy trình hủy đơn và lưu lịch sử thay đổi. Cùng một nút trên giao diện nhưng cách xử lý dữ liệu phía sau có thể khác hoàn toàn.

### 1.4. WHY — Vì sao cần quyền hoặc thao tác này?

Kiểm tra mục đích nghiệp vụ thực sự phía sau yêu cầu. Nếu stakeholder đề xuất cho nhân viên bán hàng quyền xóa đơn hàng, cần hỏi tiếp:

- Vì sao nhân viên cần xóa đơn?
- Trường hợp nào được phép xóa?
- Nếu đơn đã phát sinh thanh toán thì xử lý thế nào?
- Chuyển trạng thái sang "Đã hủy" có phù hợp hơn xóa bản ghi không?

Nhiều trường hợp nhu cầu thực là xử lý đơn không còn hiệu lực chứ không phải xóa dữ liệu. Hiểu đúng mục đích giúp đề xuất phương án an toàn hơn cho kiểm soát dữ liệu, truy vết và phân quyền.

## 2. I/O Flow: Làm rõ dòng chảy xử lý dữ liệu

Nếu CRUD Matrix cho góc nhìn về quyền và vòng đời dữ liệu, I/O Flow (Input / Process / Output) làm rõ dữ liệu đi vào hệ thống từ đâu, được xử lý theo quy tắc nào và trả kết quả cho ai.

### 2.1. WHERE — Dữ liệu đến từ đâu và đi đâu?

- **Input (Đầu vào):** Nhập trực tiếp từ người dùng, lấy từ hệ thống khác qua API hay sinh ra từ kết quả xử lý trước đó? Trường nào bắt buộc, cần kiểm tra định dạng hay tính hợp lệ gì?
- **Output (Đầu ra):** Hiển thị trên giao diện, gửi qua email, trả về hệ thống tích hợp hay lưu vào bảng dữ liệu khác? Nếu xử lý hoặc trao đổi với bên thứ ba thất bại thì phản hồi thế nào?

### 2.2. WHEN — Khi nào luồng xử lý được kích hoạt?

Một luồng xử lý có thể bắt đầu từ 4 nguồn kích hoạt:

- Người dùng thực hiện hành động trên giao diện.
- Một sự kiện phát sinh trong hệ thống.
- Hệ thống nhận dữ liệu từ nguồn bên ngoài.
- Tác vụ định kỳ (batch/scheduler) đến lịch chạy.

Ví dụ: Báo cáo doanh thu có thể tính trực tiếp khi người dùng mở màn hình hoặc tổng hợp tự động cuối ngày. Thời điểm xử lý, tần suất cập nhật và thời gian phản hồi mong muốn ảnh hưởng trực tiếp tới thiết kế kỹ thuật.

### 2.3. WHAT & HOW — Hệ thống xử lý dữ liệu ra sao?

Làm rõ toàn bộ các bước xử lý, Business Rules, nhánh rẽ và trường hợp ngoại lệ nằm giữa Input và Output.

Ví dụ với chức năng tính tổng thanh toán đơn hàng:

- **Input:** Danh sách sản phẩm (giá 1.000.000 đồng, số lượng 2), mã giảm giá (giảm 10%).
- **Process:** Kiểm tra tính hợp lệ của mã giảm giá, tính tổng tiền hàng (`1.000.000 × 2 = 2.000.000 đồng`), áp dụng mức giảm (`2.000.000 × 10% = 200.000 đồng`) trước khi cộng phí vận chuyển → tổng tiền sau giảm giá là `1.800.000 đồng` (chưa gồm phí vận chuyển). Đồng thời phải làm rõ quy tắc phụ: mã giảm giá có hạn dùng không, có mức giảm tối đa không, có áp dụng cho mọi sản phẩm không.
- **Output:** Tổng số tiền cần thanh toán, chi tiết các khoản phí và thông báo tương ứng.

Nếu chỉ ghi "Hệ thống tự động tính tổng tiền đơn hàng", Developer sẽ phải tự đoán quy tắc nghiệp vụ, dẫn đến chức năng chạy không lỗi nhưng sai kết quả doanh nghiệp mong muốn.

### 2.4. WHO — Ai nhận kết quả và cần định dạng nào?

Cùng một sự kiện nhưng từng nhóm đối tượng cần mức thông tin khác nhau. Ví dụ khi thanh toán thất bại:

- **Khách hàng:** Thông báo dễ hiểu, hướng dẫn kiểm tra thông tin hoặc thử lại.
- **Nhân viên hỗ trợ:** Mã lỗi và thông tin giao dịch để tra cứu.
- **Đội kỹ thuật:** Log chi tiết để xác định nguyên nhân.

## 3. Quy trình 4 bước kết hợp CRUD Matrix và I/O Flow

Hai kỹ thuật bổ trợ cho nhau theo hai góc nhìn: **CRUD Matrix** kiểm soát quyền và vòng đời dữ liệu; **I/O Flow** kiểm soát nguồn dữ liệu, quy tắc xử lý và đầu ra. Có thể phối hợp theo 4 bước:

1. **Bước 1 — Khai thác yêu cầu bằng 5W1H:** Đặt câu hỏi để nắm mục tiêu nghiệp vụ, đối tượng sử dụng, phạm vi dữ liệu, điều kiện thực hiện và các ngoại lệ.
2. **Bước 2 — Rà soát quyền và dữ liệu bằng CRUD Matrix:** Lập ma trận giữa vai trò và thực thể dữ liệu theo 4 thao tác Create, Read, Update, Delete để phát hiện lỗ hổng phân quyền hoặc vòng đời chưa rõ.
3. **Bước 3 — Mô tả logic xử lý bằng I/O Flow:** Làm rõ nguồn Input, điểm kích hoạt, Business Rules ở bước Process, nhánh lỗi và Output theo từng nhóm người nhận.
4. **Bước 4 — Đối chiếu với User Story và Acceptance Criteria:** Kiểm tra yêu cầu đã bao phủ đủ quyền truy cập, quy tắc xử lý và kết quả mong đợi chưa trước khi chuyển sang Developer và Tester.
