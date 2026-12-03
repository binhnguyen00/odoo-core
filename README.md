# odoo-core

Module và logic dùng chung cho các dự án Odoo 19. Các dự án Odoo khác lấy code từ repo này thay vì viết lại.

## Cấu trúc

```plaintext
odoo-core/
├── modules/
│   ├── core/      # Module lõi: theme, giao diện backend, API đăng nhập cho client, CORS, tiện ích
│   ├── shells/    # CLI gọi ORM trực tiếp, dành cho Coding Agent
│   └── oca/       # Module OCA lấy nguyên bản từ upstream (không sửa)
└── runtime/       # Script dựng database, venv, odoo.conf và chạy Odoo server
```

Một dự án dùng repo này nên có cấu trúc:

```plaintext
project/
├── modules/   # module của dự án + module từ odoo-core
└── runtime/
    ├── dev/   # mỗi thư mục là một môi trường (dev, test, prod...)
    └── prod/
```

`addons_path` trong `odoo.conf` cần trỏ tới cả thư mục chứa `core`, `shells` và thư mục `oca`, vì Odoo không tự quét thư mục con.

## Modules

### `core`

Module nền, được các module khác của dự án kế thừa. Có `auto_install: True` và phụ thuộc `base`, `web`, `mail`, `web_refresher` (OCA).

| Phần | Nội dung |
| --- | --- |
| `controllers/auth.py` | API đăng nhập cho client app (xem bên dưới). |
| `middlewares/allow_cors.py` | Patch `odoo.http.Application` để thêm header CORS vào mọi response và trả `204` cho preflight `OPTIONS`. |
| `models/ir_http.py` | Thêm `company_logo_urls` vào `session_info` để thanh điều hướng hiện logo từng công ty. |
| `models/res_users.py` | `get_admin_user_ids()` và `set_user_role('admin' \| 'user')` để thêm/bỏ user khỏi nhóm `base.group_system`. Không cho user tự đổi vai trò của chính mình. |
| `tools/clamav.py` | `scan_binary(binary, host, port, timeout)` quét mã độc qua ClamAV daemon. Trả `None` nếu sạch, raise `VirusDetected` hoặc `ScanUnavailable`. Cần thư viện `pyclamd`. |
| `views/` | Tùy biến layout web và trang đăng nhập. Chỉ admin thấy menu Ứng dụng. Ẩn menu Discuss. |
| `static/` | Theme SCSS, control panel gọn, filter bar, nút tạo/lưu/xóa/làm mới, breadcrumbs, thông báo. Ẩn mục support, tài khoản Odoo, tài liệu, cài PWA trong menu người dùng và ẩn messaging trong systray. |

#### API đăng nhập cho client

Client app (web, mobile) đăng nhập bằng tài khoản Odoo, nhận về một API key ngắn hạn rồi dùng key đó gọi JSON-2 (`/json/2/...`) và các route `/api/v1`.

| Route | Auth | Mô tả |
| --- | --- | --- |
| `POST /api/v1/auth/login` | không | Body `{"login", "password"}`, header `X-Odoo-Database`. Trả `api_key`, `session_id`, `expires_at` (8 giờ), `user`. |
| `POST /api/v1/auth/logout` | bearer | Body `{"session_id"}`. Thu hồi API key đã cấp khi đăng nhập. |
| `GET /api/v1/auth/me` | bearer | Thông tin user hiện tại. |

Gửi key qua header `Authorization: bearer <api_key>`. Chỉ user nội bộ đăng nhập được. Tài khoản bật xác thực 2 lớp bị từ chối (`403`). Odoo tự xóa key hết hạn qua autovacuum.

> CORS hiện phản chiếu mọi `Origin` kèm `Allow-Credentials: true`. Nên giới hạn danh sách origin trước khi chạy production.

### `shells`

CLI cho Coding Agent đọc/ghi dữ liệu và kiểm thử module mà không cần chạy server. Tool mở `Registry` và gọi ORM trực tiếp với quyền superuser, không đi qua HTTP/RPC, và in kết quả ra stdout dưới dạng JSON sạch.

```bash
python modules/shells/shell.py inspect -m res.partner
python modules/shells/shell.py search_read -m res.partner -d '[]' -f '["name","email"]'
python modules/shells/shell.py --rollback create -m res.partner -v '{"name": "John"}'
python modules/shells/shell.py --rollback call_kw -m res.partner --method search_count --args '[[]]'
python modules/shells/shell.py -u core exec --code "print(env['res.partner'].search_count([]))"
```

- Lệnh có sẵn: `search_read`, `create`, `write`, `unlink`, `call_kw`, `inspect`, `exec`.
- Lệnh ghi (`create`, `write`, `unlink`, `call_kw`, `exec`) tự commit. Thêm `--rollback` để chạy thử mà không lưu.
- `-u <module>` cập nhật module trước khi chạy lệnh.
- Tool đọc cấu hình từ `runtime/dev/env.py` (`ODOO_DIR`, `ODOO_CONFIG_FILE`, `DB_NAME`) và tự chạy lại bằng Python trong `runtime/dev/.venv`.

### `oca`

| Module | Phiên bản |
| --- | --- |
| `auditlog` | 19.0.2.0.2 |
| `auto_backup` | 19.0.1.0.1 |
| `web_environment_ribbon` | 19.0.1.0.0 |
| `web_notify` | 19.0.1.0.1 |
| `web_refresher` | 19.0.1.0.1 |

**Không sửa trực tiếp module trong `oca/`.** Khi cần thay đổi, tạo module mới bên ngoài rồi kế thừa (`_inherit`, `inherit_id`, asset). Lý do và quy tắc chi tiết ở [modules/oca/AGENTS.md](modules/oca/AGENTS.md).

## Runtime

Script Python để dựng và chạy Odoo theo từng môi trường. Hướng dẫn đầy đủ ở [runtime/README.md](runtime/README.md).

1. Copy `runtime/example/` thành `runtime/dev/` trong dự án và điền `env.py` (đường dẫn Odoo, thông tin Postgres, module cần cài).
2. Tạo database và user: `python database.py initial`
3. Tạo config và venv: `python odoo.py config --create`, `python odoo.py venv --create`, `python odoo.py venv --install`
4. Chạy server: `python odoo.py run --install` (lần đầu) hoặc `python odoo.py run --update --watch` (dev)

`database.py dump` gọi API `/web/database/backup` của Odoo đang chạy, tạo file `.zip` gồm database và filestore. Restore file này bằng tay trên `/web/database/manager`. Cần `ODOO_URL` và `ODOO_MASTER_PASSWORD` trong `env.py`, và `list_db` không bị tắt. `database.py` còn có `drop-db`. `odoo.py` còn có `test`, `shell`, `scaffold`, `uninstall`, `debug`. Script shell cũ nằm ở `runtime/legacy/`.

## Giấy phép

File [LICENSE](LICENSE) ở gốc repo là Apache 2.0, nhưng manifest của `core` và `shells` khai báo `LGPL-3`. Module OCA giữ giấy phép gốc của từng module.
