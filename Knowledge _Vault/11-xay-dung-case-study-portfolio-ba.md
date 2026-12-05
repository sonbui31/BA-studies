# Xây dựng Case Study cho Portfolio Business Analyst

Portfolio Business Analyst thuyết phục nhà tuyển dụng bằng cách thể hiện rõ quá trình tư duy: tiếp cận vấn đề, tìm nguyên nhân gốc, so sánh phương án, chuyển hóa thành yêu cầu triển khai được và định nghĩa cách đo hiệu quả. Dưới đây là khung 5 phần minh họa qua ví dụ **MedApp** (ứng dụng đặt lịch khám bệnh có 40% người dùng rời bỏ tại bước tìm kiếm bác sĩ).

## 1. Executive Summary: Tóm tắt vấn đề và hướng giải quyết

Mở đầu ngắn gọn để nhà tuyển dụng nắm ngay bài toán và định hướng trong 3 ý:

- **Problem Statement:** MedApp ghi nhận 40% người dùng rời bỏ tại bước tìm kiếm bác sĩ, làm thấp tỷ lệ chuyển đổi đặt lịch và ảnh hưởng mục tiêu kinh doanh.
- **Proposed Solution:** Cải tiến hệ thống bộ lọc tìm kiếm và cách hiển thị kết quả để người dùng tìm bác sĩ phù hợp nhanh hơn.
- **Expected Outcomes:** Mục tiêu giảm tỷ lệ rời bỏ từ 40% xuống 20% và tăng tỷ lệ đặt lịch thành công thêm 15% trong 3 tháng.

Lưu ý: Với dự án mô phỏng hoặc khi chưa có số liệu thật, phải ghi rõ các con số là giả định hoặc mục tiêu đề xuất (có thể tham chiếu benchmark ngành hoặc dữ liệu giả lập có cơ sở), không trình bày số tự đặt như kết quả thật.

## 2. Business Context: Bối cảnh và bằng chứng vấn đề

Giúp người đọc hiểu sản phẩm vận hành ra sao và vấn đề xuất hiện ở đâu trước khi nói về tính năng:

- **Tổng quan sản phẩm:** MedApp hỗ trợ tìm bác sĩ, xem thông tin khám bệnh và đặt lịch trực tuyến.
- **Mục tiêu kinh doanh:** Tăng lượt đặt lịch thành công, giảm tỷ lệ rời bỏ và nâng trải nghiệm người dùng.
- **Đối tượng người dùng:** Người cần tìm bác sĩ theo chuyên khoa, khu vực, chi phí và thời gian khám.

Minh họa bằng chứng vấn đề:

- **Funnel Chart:** Thể hiện số lượng người dùng qua từng bước trong luồng đặt lịch để chỉ ra điểm rơi 40% ở bước tìm kiếm.
- **Phản hồi người dùng (mô phỏng có gắn nhãn):** Ví dụ "Không biết nên chọn bác sĩ nào", "Quá ít bộ lọc", "Tìm bác sĩ phù hợp mất quá nhiều thời gian".

## 3. Problem Analysis & Solution Evaluation: Phân tích nguyên nhân và so sánh phương án

### Phân tích hiện trạng (As-Is Analysis)

Chỉ rõ nguyên nhân ở luồng tìm kiếm hiện tại của MedApp:

- Bộ lọc hạn chế, chỉ cho tìm theo chuyên khoa và địa điểm.
- Kết quả tìm kiếm thiếu thông tin ra quyết định như giá khám, lịch trống, kinh nghiệm và đánh giá bác sĩ.
- Người dùng phải thao tác qua nhiều màn hình để so sánh và chọn bác sĩ.

Kết hợp ảnh giao diện hiện tại với sơ đồ BPMN hoặc Flowchart và đánh dấu các bước gây ma sát dẫn tới rời bỏ.

### Đánh giá phương án (Alternative Analysis)

Cân nhắc nhiều hướng trước khi chọn thay vì đưa ra một giải pháp duy nhất:

- **Phương án A:** Bổ sung bộ lọc chi tiết (giá khám, kinh nghiệm, giới tính, chuyên khoa).
- **Phương án B:** Xây dựng tính năng gợi ý bác sĩ bằng AI.
- **Phương án C:** Giữ bộ lọc cũ, chỉ cải tiến giao diện hiển thị kết quả.

So sánh các phương án theo các tiêu chí: mức đáp ứng nhu cầu người dùng, hiệu quả kỳ vọng, chi phí triển khai, độ phức tạp và rủi ro. Giải thích rõ lý do chọn Phương án A (giải quyết trực tiếp điểm nghẽn hiện tại, phạm vi rõ, phù hợp nguồn lực giả định) thay vì chọn công nghệ phức tạp nhất.

## 4. Solution Design: Thiết kế giải pháp và chuyển hóa thành yêu cầu

Mô tả cụ thể những thay đổi hệ thống của phương án đã chọn:

- Bổ sung bộ lọc theo mức giá khám, số năm kinh nghiệm, giới tính bác sĩ và ngôn ngữ tư vấn.
- Hiển thị thêm ảnh đại diện, chuyên môn, số năm kinh nghiệm, đánh giá của người bệnh và lịch khám gần nhất trên danh sách kết quả.
- Cho phép kết hợp nhiều điều kiện lọc cùng lúc.

Đính kèm các tài liệu BA thể hiện khả năng chuyển hóa giải pháp thành đặc tả:

- **Wireframe / Mockup (Figma):** Minh họa màn hình tìm kiếm và danh sách kết quả sau cải tiến, giải thích rõ từng thành phần giao diện phục vụ nhu cầu nào.
- **User Story & Acceptance Criteria:**
  - Ví dụ User Story: *"Là một người dùng, tôi muốn lọc danh sách bác sĩ theo mức giá khám để tìm được bác sĩ phù hợp với ngân sách của mình."*
  - Bổ sung Acceptance Criteria rõ ràng để làm rõ điều kiện nghiệm thu cho từng Story.

## 5. Implementation Roadmap & Success Metrics: Lộ trình và đo lường hiệu quả

### Lộ trình triển khai (Roadmap)

Chia phạm vi thành từng giai đoạn thay vì làm tất cả cùng lúc:

- **Giai đoạn 1 (MVP/MVF):** Ưu tiên bộ lọc giá khám và kinh nghiệm bác sĩ để giải quyết nhanh nhu cầu thu hẹp lựa chọn.
- **Giai đoạn 2:** Bổ sung bộ lọc theo đánh giá, giới tính và loại bảo hiểm áp dụng dựa trên phản hồi thực tế từ giai đoạn 1.

### Chỉ số đo lường (Success Metrics)

Xác định bộ chỉ số kiểm chứng hiệu quả sau triển khai, kèm công thức tính, nguồn dữ liệu và mốc đo (so sánh trước và sau phát hành):

- Tỷ lệ người dùng sử dụng bộ lọc tìm kiếm.
- Tỷ lệ chuyển đổi từ trang kết quả tìm kiếm sang trang chi tiết bác sĩ.
- Tỷ lệ chuyển đổi từ tìm kiếm sang đặt lịch thành công.
- Thời gian trung bình để hoàn tất đặt lịch.
- Tỷ lệ người dùng rời bỏ tại bước tìm kiếm.
