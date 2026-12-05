# Đặc tả Use Case: Cấu trúc, ví dụ và cách áp dụng linh hoạt

Use Case mô tả cách người dùng hoặc hệ thống ngoài tương tác với phần mềm để đạt một mục tiêu cụ thể, gồm các bước thực hiện, phản hồi của hệ thống và những tình huống phát sinh. Mục tiêu của bản đặc tả Use Case là giúp Developer biết cần xây dựng gì và Tester biết cần kiểm thử những tình huống nào mà không phải tự suy đoán nghiệp vụ.

## 1. Các thành phần cơ bản của một Use Case

| Thành phần | Ý nghĩa |
|---|---|
| **Use Case Name** | Tên chức năng hoặc mục tiêu người dùng muốn thực hiện |
| **Objective** | Mục đích của Use Case, giải thích chức năng được tạo ra để làm gì |
| **Actors** | Các đối tượng tương tác với hệ thống (người dùng, nhóm người dùng nghiệp vụ hoặc hệ thống ngoài) |
| **Pre-condition** | Ràng buộc hoặc điều kiện phải thỏa mãn trước khi Use Case bắt đầu |
| **Trigger** | Sự kiện hoặc hành động kích hoạt Use Case |
| **Basic Flow** | Luồng xử lý chính (Happy Path) gồm các bước thông thường để đạt mục tiêu |
| **Alternative Flows** | Các luồng thay thế cho luồng chính (ví dụ chọn phương thức thực hiện khác) |
| **Exceptional Flows** | Các tình huống ngoại lệ, lỗi hoặc sự cố xảy ra trong quá trình thực hiện |
| **Post-condition** | Trạng thái hoặc kết quả hệ thống cần đạt sau khi Use Case hoàn tất |

## 2. Ví dụ đặc tả Use Case (theo IIBA): Tạo tài khoản Spotify

- **Use Case Name:** Tạo tài khoản Spotify
- **Objective:** Cho phép người dùng tạo tài khoản Spotify mới để truy cập và sử dụng dịch vụ nghe nhạc trực tuyến.
- **Actor:** Người dùng
- **Pre-condition:** Người dùng chưa có tài khoản Spotify.
- **Trigger:** Người dùng nhấn nút "Sign Up" trên trang web Spotify.

### Basic Flow (Luồng chính)

1. Người dùng truy cập trang đăng ký của Spotify.
2. Người dùng nhập thông tin cá nhân gồm tên, email, mật khẩu, ngày sinh và giới tính.
3. Người dùng xác nhận đăng ký.
4. Hệ thống xác thực tính hợp lệ của thông tin và tạo tài khoản mới.
5. Hệ thống thông báo đăng ký thành công và điều hướng người dùng đến trang tải ứng dụng Spotify.

### Alternative Flow (Luồng thay thế — Đăng ký bằng Google hoặc Facebook)

1. Tại bước 2 của luồng chính, người dùng chọn tùy chọn đăng ký bằng tài khoản Google hoặc Facebook.
2. Hệ thống yêu cầu người dùng xác nhận đăng nhập vào tài khoản Google hoặc Facebook.
3. Hệ thống xác thực thông tin từ tài khoản đã chọn và tạo tài khoản Spotify mới.
4. Hệ thống thông báo đăng ký thành công và điều hướng người dùng tới trang tải ứng dụng.

### Exceptional Flows (Luồng ngoại lệ)

- **Email sai định dạng:** Hiển thị thông báo `"This email is invalid. Make sure it's written like example@email.com"`.
- **Email đã tồn tại:** Hiển thị thông báo `"There's already an account for this email. Log in to your account or sign up with a different email"`.
- **Giá trị `[Ngày]` rỗng hoặc không phải ngày hợp lệ trong tháng:** Hiển thị thông báo `"Enter a valid day of the month"`.
- **Giá trị `[Năm]` rỗng hoặc nhỏ hơn 1900:** Hiển thị thông báo `"Enter a valid year"`.
- **Chưa chọn giới tính:** Hiển thị thông báo `"Select your gender"`.

Với mỗi ngoại lệ, BA cần ghi rõ điều kiện xảy ra, phản hồi của hệ thống và thông báo lỗi tương ứng.

### Post-condition (Điều kiện sau khi hoàn tất)

- Tài khoản Spotify mới được tạo thành công.
- Thông tin tài khoản được lưu trong hệ thống Spotify.
- Người dùng có thể đăng nhập và sử dụng dịch vụ nghe nhạc trực tuyến theo điều kiện của hệ thống.

## 3. Áp dụng linh hoạt format đặc tả trong dự án thực tế

Không bắt buộc lúc nào cũng tách cứng Basic Flow, Alternative Flow và Exceptional Flow dưới dạng văn bản thuần. Tùy quy trình và tiêu chuẩn tài liệu của từng doanh nghiệp, BA có thể kết hợp hoặc chuyển đổi hình thức:

- **Activity Diagram:** Biểu diễn luồng xử lý chính và các nhánh rẽ bằng sơ đồ để cả nhóm dễ theo dõi trình tự.
- **Business Rules:** Tách riêng các quy tắc kiểm tra dữ liệu (định dạng email, kiểm tra trùng email, gán gói tài khoản mặc định) sang bảng Business Rules để tránh lặp lại và giúp Developer, Tester tra cứu nhanh.
- **Tách Use Case độc lập:** Khi một luồng thay thế có thể đứng như một mục tiêu hoặc chức năng riêng, có thể tách thành Use Case độc lập thay vì dồn vào Alternative Flow.

Khi tham gia dự án mới, BA cần tìm hiểu cấu trúc tài liệu công ty đang dùng và tuân theo. Nếu thấy format hiện tại có thể cải thiện, cần trao đổi và thống nhất với team hoặc Lead trước khi sửa cấu trúc. Trọng tâm không nằm ở mẫu cố định nào, mà ở yêu cầu rõ ràng, nhất quán và đủ chi tiết để các bên hiểu đúng nghiệp vụ.
