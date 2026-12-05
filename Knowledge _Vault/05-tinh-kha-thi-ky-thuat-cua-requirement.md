# Tính khả thi kỹ thuật của Requirement

Một requirement mô tả chính xác nhu cầu kinh doanh vẫn có thể không triển khai được ngay. Nếu BA chỉ nhìn bài toán từ góc độ nghiệp vụ mà bỏ qua kiến trúc hệ thống, công nghệ và ràng buộc kỹ thuật, giải pháp đề xuất dễ xa rời thực tế.

Ví dụ: BA yêu cầu đồng bộ dữ liệu khách hàng theo thời gian thực từ 5 hệ thống legacy có cấu trúc khác nhau và hiển thị đầy đủ trên một màn hình trong vòng 0,5 giây. Về nghiệp vụ, yêu cầu này hợp lý (tập trung dữ liệu, giảm thời gian tra cứu). Về kỹ thuật, trước khi đưa vào phát triển cần kiểm tra: 5 hệ thống cũ có hỗ trợ API đồng bộ không, chuyển đổi cấu trúc dữ liệu ra sao, cơ sở dữ liệu hiện tại có chịu được tốc độ truy xuất 0,5 giây không.

Nếu không trao đổi trước với Tech Lead hoặc Solution Architect, đội phát triển sẽ tốn thời gian đánh giá lại và yêu cầu chỉnh sửa, làm tăng chi phí và kéo chậm tiến độ dự án.

## Bốn cách bảo đảm Requirement vừa đúng nghiệp vụ vừa khả thi kỹ thuật

### 1. Đưa đội phát triển vào phân tích từ sớm

Không chờ hoàn thiện tài liệu rồi mới bàn giao cho Developer. Trao đổi với Developer, Tech Lead hoặc Solution Architect ngay ở bước phân tích giúp nhận diện sớm giới hạn kỹ thuật, phụ thuộc hệ thống và các phương án triển khai phù hợp.

### 2. Nắm kiến thức nền về kiến trúc hệ thống

BA không cần lập trình chuyên sâu nhưng cần hiểu các thành phần hệ thống vận hành và tương tác ra sao: API, Database, Backend, Frontend, Authentication và System Integration. Nền tảng này giúp BA đặt đúng câu hỏi và tránh viết các yêu cầu thiếu khả thi.

### 3. Thực hiện Impact Analysis trước khi đề xuất thay đổi

Mỗi yêu cầu mới đều có khả năng tác động đến các thành phần đang chạy. Trước khi chốt đề xuất, BA cần kiểm tra 5 câu hỏi:

- Yêu cầu này ảnh hưởng đến những module nào?
- Có cần thay đổi cấu trúc Database hoặc cập nhật API không?
- Có phụ thuộc vào hệ thống bên thứ ba hoặc nguồn dữ liệu ngoài không?
- Những chức năng hiện có nào có nguy cơ bị ảnh hưởng sau khi triển khai?
- Có phát sinh rủi ro về hiệu năng, bảo mật hoặc khả năng mở rộng không?

### 4. Mô hình hóa cách giải pháp vận hành

Kết hợp văn bản với Flowchart, Sequence Diagram hoặc Component Diagram để minh họa luồng xử lý, tương tác giữa các thành phần và điểm tích hợp giữa các hệ thống. Cách này giúp khối Business và đội kỹ thuật thống nhất cách hiểu về giải pháp trước khi bước vào lập trình.

## Nguyên tắc phối hợp

BA không tự quyết định mọi vấn đề kỹ thuật, nhưng cần đủ kiến thức để nhận diện rủi ro, đặt đúng câu hỏi và phối hợp với đội kỹ thuật chọn phương án vừa đáp ứng mục tiêu kinh doanh vừa phù hợp năng lực hệ thống.
