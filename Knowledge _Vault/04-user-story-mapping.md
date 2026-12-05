# User Story Mapping: Nhìn toàn bộ hành trình người dùng

Trong dự án phần mềm, Product Backlog có thể chứa hàng chục User Story rời rạc (ví dụ với ứng dụng đặt xe: đăng nhập, nhập điểm đón, chọn điểm đến, xem giá cước, chọn loại xe, xác nhận chuyến, thanh toán). Nếu chỉ nhìn một danh sách dài trên Jira hoặc Excel, cả nhóm khó trả lời: người dùng đi qua các bước theo thứ tự nào, tính năng nào tối thiểu để hoàn thành mục tiêu, và phiên bản đầu tiên nên ưu tiên gì khi thời gian giới hạn.

User Story Mapping giải quyết khoảng trống này bằng cách đặt các User Story lên hành trình người dùng.

## 1. Hạn chế khi chỉ quản lý User Story bằng Backlog phẳng

- **Thiếu bối cảnh người dùng:** Nhóm biết cần xây tính năng gì nhưng không thấy vị trí của tính năng đó trong hành trình sử dụng.
- **Khó thống nhất thứ tự ưu tiên:** Khi danh sách quá dài, việc chọn tính năng làm trước dễ biến thành tranh luận cảm tính giữa các bên.
- **Khó nhìn bức tranh tổng thể:** Developer, BA, Product Owner và Stakeholder dễ tập trung vào từng mục lẻ mà mất cái nhìn về sự kết nối giữa các tính năng.
- **Dễ bỏ sót yêu cầu:** Xem từng Story độc lập khiến nhóm khó phát hiện bước bị thiếu trong hành trình người dùng.

## 2. Cấu trúc hai chiều của User Story Mapping

User Story Mapping trực quan hóa các User Story theo hai chiều:

- **Chiều ngang (Horizontal):** Các hoạt động và bước thao tác của người dùng theo trình tự từ đầu đến cuối (User Journey).
- **Chiều dọc (Vertical):** Các User Story chi tiết thuộc từng bước, xếp từ trên xuống dưới theo mức độ ưu tiên.

## 3. Bốn bước xây dựng User Story Map (Ví dụ ứng dụng đặt xe)

### Bước 1: Xác định các hoạt động chính (User Activities)

Liệt kê các chặng lớn người dùng cần đi qua để đạt mục tiêu, tạo thành trục chính của Story Map:

`Đăng ký/Đăng nhập → Tìm kiếm và đặt xe → Thực hiện chuyến đi → Kết thúc và thanh toán`

### Bước 2: Phân rã thành các bước cụ thể (User Tasks)

Xác định những công việc người dùng thực hiện trong từng hoạt động. Ví dụ với giai đoạn **Tìm kiếm và đặt xe**:

- **Chỉ định hành trình:** Nhập địa điểm đón và điểm đến.
- **Lựa chọn chuyến đi:** Xem giá, thời gian dự kiến và so sánh các loại xe.
- **Xác nhận đặt chuyến:** Kiểm tra thông tin và gửi yêu cầu đặt xe.

Lưu ý: User Task không phải thao tác quá nhỏ (như nhấn một nút hay gõ một ký tự), mà là một công việc có ý nghĩa trong hành trình đạt mục tiêu.

### Bước 3: Viết User Story và Acceptance Criteria cho từng Task

Phân rã từng User Task thành yêu cầu chi tiết. Ví dụ tại Task **Lựa chọn chuyến đi**:

- **User Story:** "Là một hành khách, tôi muốn xem và so sánh thông tin của các loại xe để lựa chọn chuyến đi phù hợp với nhu cầu của mình."
- **Acceptance Criteria (AC):**
  - Hiển thị giá cước ước tính cho từng loại xe.
  - Hiển thị thời gian dự kiến xe đến đón.
  - Hiển thị số chỗ ngồi của từng loại xe.
  - Cho phép người dùng chọn loại xe mong muốn.

### Bước 4: Sắp xếp và ưu tiên User Story theo chiều dọc

BA và Product Owner đánh giá mức độ ưu tiên của từng Story dựa trên giá trị cho người dùng, mục tiêu kinh doanh và nguồn lực triển khai (tránh chọn theo cảm tính). Các Story cần thiết để hoàn thành hành trình chính đặt ở hàng trên cùng; tính năng bổ sung hoặc ít cấp thiết hơn xếp bên dưới.

## 4. Ứng dụng của User Story Mapping trong phát triển sản phẩm

- **Xác định MVP (Minimum Viable Product):** Đường cắt ngang ở hàng trên cùng cho thấy tập tính năng tối thiểu để người dùng đi trọn hành trình chính trong lần phát hành đầu.
- **Lập kế hoạch phát hành (Release Planning):** Chia phạm vi thành nhiều đợt rõ ràng (Release 1 làm chức năng lõi, Release 2 thêm tính năng nâng cao, Release 3 cải thiện trải nghiệm), giúp Stakeholder theo dõi định hướng sản phẩm.
- **Phát hiện yêu cầu bị thiếu:** Nhìn trọn hành trình giúp BA sớm nhận ra bước bị bỏ sót, tình huống ngoại lệ hoặc điểm đứt gãy trải nghiệm.
- **Tăng hiệu quả giao tiếp giữa các bên:** Cả nhóm trao đổi trên cùng một bản đồ; Developer hiểu bối cảnh triển khai, PO dễ đánh giá giá trị và Stakeholder nắm phạm vi trực quan.

## 5. Điểm cần nhớ

Thay vì bắt đầu bằng câu hỏi "Cần xây những tính năng nào?", User Story Mapping đưa BA quay về câu hỏi "Người dùng cần làm gì để đạt mục tiêu của họ?". Cách tiếp cận này giúp tránh tình trạng User Story rời rạc và giữ kết nối giữa nhu cầu người dùng, mục tiêu kinh doanh và giải pháp kỹ thuật.
