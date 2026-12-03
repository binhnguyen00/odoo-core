# Ghi chú cho agent: thư mục `oca/`

Thư mục này chứa các module bên thứ ba (OCA) được đưa vào làm addon.

**Tuyệt đối không sửa bất kỳ thứ gì trong thư mục này.** Áp dụng cho mọi file và thư mục bên trong `oca/`, gồm `.py`, `.js`, `.xml`, `.scss`, `__manifest__.py`, `.po`, file tĩnh và file dữ liệu.

- Không chỉnh sửa, thêm, xoá, đổi tên, hay di chuyển file/thư mục nào bên trong `oca/`.
- Không sửa `version`, `category`, `depends` hay bất kỳ khoá nào trong manifest.
- Không format lại code, không "sửa lỗi nhỏ", không xoá file rác hay cache.
- Không chạy lệnh làm thay đổi cây làm việc trong `oca/` như `git checkout`, `git restore`, `git clean`, `git stash`, `git reset`, hay `sed -i`/formatter ghi đè.
- Không nâng cấp module bằng cách thay thế code cũ bằng bản mới, dù là từ upstream.

**Chỉ được phép kế thừa.** Khi cần thay đổi hành vi, nâng cấp, hoặc vá lỗi của module trong `oca/`:

- Tạo module mới bên ngoài `oca/` (ví dụ trong `server/modules/`) và kế thừa/override bằng `_inherit`, template inherit (`inherit_id`), hoặc asset extension trong `__manifest__.py`.
- Nếu bản nâng cấp cần thay thế hẳn một module, tạo module mới với tên khác, không ghi đè module gốc.
- Nếu phát hiện lỗi trong module OCA, chỉ báo cho người dùng và đề xuất cách xử lý bằng kế thừa; không tự sửa.

**Ngoài phạm vi ghi chú này:** Cấu hình `addons_path` trong `server/runtime/*/odoo.conf` không nằm trong `oca/` và vẫn có thể được chỉnh sửa khi người dùng yêu cầu.

**Lý do:** Các module này lấy từ upstream OCA. Mọi chỉnh sửa trực tiếp sẽ bị mất khi đồng bộ lại và làm khó so sánh với bản gốc. Kế thừa giữ nguyên bản gốc và tách biệt phần tuỳ chỉnh của dự án.
