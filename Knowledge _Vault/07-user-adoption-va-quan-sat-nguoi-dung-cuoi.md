# User Adoption và quan sát người dùng cuối: Vì sao hệ thống không bug vẫn bị từ chối?

Một dự án nâng cấp hệ thống nội bộ có thể hội đủ điều kiện kỹ thuật: ngân sách tốt, đội ngũ mạnh, tài liệu đầy đủ, phỏng vấn trưởng phòng, mapping chức năng hệ thống cũ, kiểm thử kỹ trước go-live và không có lỗi kỹ thuật nghiêm trọng. Tuy nhiên, khi vận hành thực tế, hiệu suất các phòng ban lại giảm:

- Quy trình mới phát sinh thêm bước khiến nhân viên tốn nhiều thời gian thao tác hơn.
- Người dùng khó tìm các chức năng quen thuộc.
- Một số nhân viên chủ động quay lại hệ thống cũ để làm việc.
- Các phòng ban vẫn duy trì cách tổng hợp báo cáo cũ dù hệ thống mới đã đổi cấu trúc.

## Nguyên nhân gốc rễ

Đội dự án dành phần lớn thời gian tìm hiểu hệ thống và phỏng vấn cấp quản lý, nhưng chưa tìm hiểu cách người dùng trực tiếp làm việc hằng ngày. Những người thao tác liên tục mỗi ngày không được quan sát trực tiếp: họ mở màn hình nào trước, thao tác nào lặp nhiều nhất và bước nào đang gây chậm.

Phản hồi thực tế từ một nhân viên kế toán cho thấy rõ vấn đề:

> "Cái cũ em bấm không cần nhìn, cái mới nhìn hoài mà không biết tìm nút đâu."

## Ba bài học cho Business Analyst

### 1. Không chỉ phỏng vấn quản lý, hãy quan sát người trực tiếp sử dụng

Quản lý cung cấp góc nhìn về mục tiêu và quy trình tổng thể, còn người trực tiếp thao tác mới hiểu rõ vướng mắc ở từng bước. BA cần kết hợp phỏng vấn, quan sát thực tế (Shadowing) và trao đổi với End Users để phát hiện điểm nghẽn thật sự, bởi một thao tác nhỏ bất tiện có thể làm chậm cả quy trình.

### 2. Tìm hiểu người dùng cần làm gì thay vì chỉ liệt kê hệ thống cần có gì

Hệ thống đủ tính năng theo danh sách vẫn có thể thất bại nếu không khớp nhịp làm việc thực tế. BA cần nắm rõ công việc hằng ngày, các bước đang làm, điểm gây bất tiện và kết quả người dùng mong muốn để đề xuất giải pháp cải thiện công việc, thay vì chỉ chuyển chức năng cũ sang giao diện mới.

### 3. Go-live chưa phải điểm kết thúc của dự án

Sau khi triển khai, BA cần theo dõi mức độ sử dụng (User Adoption), thu thập phản hồi và đánh giá giải pháp có thực sự cải thiện hiệu suất công việc hay không. Nếu người dùng liên tục gặp khó khăn, né tránh hệ thống mới hoặc quay lại cách làm cũ, đó là tín hiệu phải ghi nhận và điều chỉnh kịp thời.

Thành công của dự án được đo bằng việc người dùng chấp nhận hệ thống và làm việc hiệu quả hơn, không chỉ bằng việc phần mềm chạy đúng tài liệu và không có bug.
