# Shells for Coding Agents

Công cụ dòng lệnh Odoo dành riêng cho Coding Agent kiểm thử và phát triển modules.

Cách sử dụng, danh sách subcommand và cờ toàn cục được mô tả trong skill `odoo-shell` (`.claude/skills/odoo-shell/SKILL.md`). README này chỉ mô tả đặc điểm kỹ thuật của công cụ.

## Đặc điểm phục vụ Agent

* **100% Clean JSON**: Tự động lọc toàn bộ Odoo logs và Python warnings trên stdout; Agent có thể parse trực tiếp kết quả.
* **Traceback đầy đủ**: Khi xảy ra lỗi ORM/Python, response trả về stack trace chi tiết giúp Agent định vị dòng lỗi ngay lập tức.
* **Auto-Discovery**: Tự động đọc cấu hình dev từ `server/runtime/dev/env.py`, thiết lập `PYTHONPATH` cho Odoo và modules.
