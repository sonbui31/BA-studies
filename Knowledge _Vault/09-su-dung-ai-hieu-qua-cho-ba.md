# Sử dụng AI hiệu quả cho Business Analyst: Tránh bẫy Copy-Paste

Rủi ro lớn nhất khi IT Business Analyst dùng AI không chỉ nằm ở việc công cụ đôi khi trả lời sai, mà ở cảm giác "đã hiểu bài toán" trong khi thực tế chỉ đang đọc lại nội dung AI tạo ra. AI có thể rút ngắn thời gian viết User Story, Use Case, BRD/SRS từ vài giờ xuống vài phút, nhưng khả năng phân tích độc lập của BA mới là điều quyết định chất lượng giải pháp.

## 1. Ba rủi ro phổ biến khi BA lạm dụng AI

### Nhầm lẫn giữa tài liệu chỉn chu và giải pháp đúng nghiệp vụ

Đưa nguyên yêu cầu thô của khách hàng vào AI rồi dùng luôn bản đặc tả nhận được dễ tạo ra tài liệu đẹp hình thức nhưng sai hoặc thiếu nghiệp vụ. Ví dụ, với chức năng quản lý đơn hàng, AI nhanh chóng viết đủ luồng đặt hàng, thanh toán và xác nhận, nhưng không thể tự biết quy định nội bộ của doanh nghiệp:

- Khách hủy đơn sau khi thanh toán thì quy trình hoàn tiền chạy ra sao?
- Thanh toán thất bại nhưng hệ thống đã ghi nhận đơn thì xử lý thế nào?
- Sản phẩm hết hàng đúng lúc khách đang thanh toán thì phản hồi gì?
- Ai có quyền đổi trạng thái đơn hàng và cần điều kiện nào?

AI chỉ gợi ý tình huống phổ biến; BA phải đào sâu quy tắc thực tế của doanh nghiệp.

### Để AI quyết định thay thay vì dùng AI để phản biện

Tin ngay câu trả lời đầu tiên của AI rất nguy hiểm vì AI có xu hướng phát triển tiếp giả định sai của người hỏi thành một phương án nghe rất hợp lý. Ví dụ, nếu BA giả định hủy đơn sẽ tự động hoàn tồn kho, AI sẽ mô tả chi tiết luồng đó, dù thực tế doanh nghiệp bắt buộc bộ phận kho kiểm tra và xác nhận trước khi cộng lại tồn kho.

Thay vì chỉ yêu cầu "Hãy viết quy trình xử lý đơn hàng", nên hỏi AI để phản biện:

- Có trường hợp ngoại lệ nào chưa được đề cập?
- Quy trình này đang dựa trên những giả định nào?
- Có điểm nào mâu thuẫn về logic nghiệp vụ không?
- Nếu một bước thất bại, hệ thống cần xử lý thế nào?

Mọi gợi ý của AI đều phải đối chiếu lại với khách hàng và các bên liên quan.

### Hoàn thành đầu việc nhưng không tích lũy được năng lực

Với Fresher và Junior BA, năng lực hình thành qua việc tiếp xúc nghiệp vụ, đặt câu hỏi, xử lý mâu thuẫn và trao đổi với đội kỹ thuật (ví dụ giải thích cho Dev lý do cần trạng thái trung gian, hoặc đánh giá tác động khi khách đổi yêu cầu). Nếu gặp câu hỏi nào cũng dán vào AI rồi chuyển tiếp câu trả lời mà không tự hiểu bản chất, BA dễ bị lộ lỗ hổng khi họp trực tiếp với khách hàng hoặc bảo vệ giải pháp trước Tech Lead.

## 2. Ba nguyên tắc sử dụng AI đúng cách cho BA

1. **Tự phân tích trước khi hỏi AI:** Tự xác định mục tiêu nghiệp vụ, các bên liên quan, luồng xử lý, dữ liệu đầu vào và đầu ra trước, rồi mới dùng AI để rà các tình huống có thể còn sót.
2. **Dùng AI để phản biện thay vì chỉ sinh nội dung:** Yêu cầu AI kiểm tra giả định, tìm lỗ hổng logic, liệt kê Edge Cases và phân tích tác động khi thay đổi tính năng.
3. **Luôn kiểm chứng và chịu trách nhiệm với đầu ra:** BA là người chịu trách nhiệm về tính chính xác của yêu cầu và giải pháp. Mọi tài liệu có AI hỗ trợ đều phải đối chiếu nghiệp vụ, xác nhận với Stakeholders và thống nhất với Dev trước khi triển khai.

Khi công việc tổng hợp và tạo bản nháp ngày càng được tự động hóa, tư duy phản biện, hiểu sâu nghiệp vụ và khả năng thiết kế giải pháp là năng lực tạo nên giá trị thực của BA.
