---
name: ba-diagram
description: Dùng diagram-design để vẽ lại sơ đồ BA có sẵn thành HTML/SVG/PNG, giữ nguồn Mermaid hoặc BPMN và kiểm tra fidelity. Dùng khi người dùng gọi $ba-diagram (Codex) hoặc /ba-diagram (Claude Code), hoặc yêu cầu thiết kế lại sơ đồ trong BA-agent; không dùng cho wireframe màn hình.
---

# BA + diagram-design

Nhận cú pháp ngắn: `$ba-diagram <đường dẫn sơ đồ hoặc Markdown> [mục đích/kích thước]` trong Codex, `/ba-diagram <...>` trong Claude Code.

Thư mục làm việc của skill là `BA-agent/`. Nếu agent được mở ở thư mục khác, xác định thư mục `BA-agent/` chứa skill này trước khi chạy lệnh.

1. Đọc `so_do.md` mục 14.2 và `../tool/diagram-design/skills/diagram-design/SKILL.md` cùng reference đúng loại sơ đồ. Nếu skill diagram-design đã được cài ở vị trí khác, dùng bản cài được người dùng chọn.
2. Nếu người dùng chưa chỉ file, chạy `python scripts/diagram_design_inventory.py .` và đề xuất sơ đồ phù hợp. Không tự chọn một sơ đồ bất kỳ để vẽ.
3. Với Mermaid importer hỗ trợ, dùng `mermaid_extract.py` trên file và chỉ số khối bắt đầu từ 0, sau đó vẽ theo diagram-design. Với `journey`/`gantt`, đọc nguồn và vẽ lại thủ công vì importer hiện chưa hỗ trợ. Với BPMN, giữ `.json`/`.bpmn` và ảnh quy trình chuẩn; nếu cần slide, tạo một sơ đồ diễn giải riêng có liên kết về BPMN.
4. Trước sơ đồ đầu tiên, làm bước chọn style guide/profile trong skill diagram-design. Chọn kích thước, mức chi tiết và người đọc từ yêu cầu; hỏi khi các lựa chọn này quyết định nội dung mà không thể suy ra.
5. Lưu HTML tự chứa, xuất SVG/PNG khi cần, kèm bảng fidelity ghi phần giữ, gộp và lược bỏ. Chạy kiểm tra nguồn BA (`diagram_check.py` hoặc `bpmn_tool.py check`), `self_check.py` và `verify_geometry.py` của diagram-design; xem ảnh ở kích thước sử dụng thực tế trước khi thay hình trong tài liệu.

Không thay nguồn nghiệp vụ bằng bản vẽ trình bày. Không gọi bản vẽ diễn giải là BPMN 2.0.
