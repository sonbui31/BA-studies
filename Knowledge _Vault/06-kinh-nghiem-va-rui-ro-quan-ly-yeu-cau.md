# Kinh nghiệm và rủi ro thường gặp trong quản lý yêu cầu

## 1. Bảy thực hành quản lý yêu cầu hiệu quả

- **Phân loại yêu cầu rõ ràng:** Nhóm yêu cầu theo module, feature hoặc phòng ban tùy đặc thù dự án.
- **Gửi biên bản họp (MoM) sau mỗi buổi làm việc:** Ghi đầy đủ nội dung đã thống nhất và gửi lại cho các bên để giữ tính minh bạch của yêu cầu.
- **Ghi rõ tên người đưa yêu cầu:** Trong URD và BRD, ghi đích danh tên stakeholder đưa ra yêu cầu thay vì chỉ ghi tên phòng ban.
- **Đánh mã định danh nhất quán:** Dù quản lý bằng Use Case hay User Story, mọi mục cần có mã theo quy ước module (ví dụ với module quản lý khách hàng: `CMUC0001`, `CMUS0001`).
- **Ghi đầy đủ quan hệ liên kết trong Requirement Traceability:** Điền rõ các yêu cầu có liên quan (`related`) với nhau trong file truy vết để thuận tiện khi đánh giá tác động.
- **Lưu lịch sử chỉnh sửa (Revision History / Change Log):** Bảo lưu đầy đủ lịch sử thay đổi cho từng lần cập nhật tài liệu.
- **Tổ chức cấu trúc thư mục tài liệu hợp lý:** Sắp xếp tài liệu và nguồn tham chiếu theo cây thư mục nhất quán để dễ tra cứu và quản lý phiên bản:

```text
BA Team/
├── References/
├── Highlevel Documents/
├── Planning/
└── Documents/
    ├── WIP/
    ├── Final/
    └── Archived/
```

## 2. Ba rủi ro thường gặp

- **Hiểu và ghi nhận sai yêu cầu:** Rủi ro phổ biến nhất, bắt nguồn từ việc phân tích chưa đủ sâu hoặc ngại xác nhận lại (confirm) yêu cầu với khách hàng.
- **Mất kiểm soát thay đổi (Change Request):** Khi nhận CR, BA dễ mắc thói quen sửa thẳng vào tài liệu ngay mà không ghi nhận qua file tracking trước. Hậu quả là mất dấu phiên bản và phân tích ảnh hưởng (Impact Analysis) bị thiếu sót.
- **Không duy trì file tracking:** Do áp lực tiến độ, BA hay bỏ quên việc cập nhật bảng theo dõi khi xuất hiện yêu cầu liên quan, yêu cầu mới hoặc yêu cầu bị loại bỏ, làm đứt gãy truy vết về sau.
