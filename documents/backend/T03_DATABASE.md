# T03 — hiểu và tự kiểm tra database

Phạm vi: migration và JPA mapping trong `backend_app/`. Chưa có repository/service/controller nghiệp vụ hoặc API đăng ký, tạo ví, thu/chi. Contract API vẫn v1.0.0, không đổi.

## Bước 1: Flyway tạo cấu trúc bảng

SQL nằm trong `backend_app/src/main/resources/db/migration/`:

| File | Vai trò |
|---|---|
| V1__users_and_auth.sql | users, auth_sessions, refresh_tokens; chỉ lưu hash mật khẩu/refresh token, không seed user |
| V2__wallets_and_categories.sql | wallets, categories; ví VND và unique tên theo owner |
| V3__financial_records.sql | transactions, savings_goals, goal_entries, transfers, idempotency_requests; FK/CHECK/index cho dữ liệu tài chính |
| V4__seed_categories.sql | 7 danh mục EXPENSE và 4 INCOME theo DATABASE.md; không tạo dữ liệu tài chính demo |

Khi ứng dụng khởi động, Flyway đọc `flyway_schema_history` và chỉ chạy migration chưa có. Khởi động lại không seed trùng. Những migration đã áp dụng phải được giữ nguyên; thay schema tiếp theo bằng V5 trở đi, không xóa history hoặc chạy repair để bỏ qua sai checksum.

Khóa ngoại giữ liên kết tồn tại, dùng RESTRICT khi xóa/cập nhật khóa cha. CHECK kiểm tra các giá trị trong một hàng: tiền hợp lệ, VND, enum hợp lệ, version không âm, hai ví transfer khác nhau. Unique chặn email trùng, tên ví cùng owner, hash refresh trùng và key idempotency cùng owner.

Tên ví/email dùng collation không phân biệt hoa thường nhưng phân biệt dấu. Ví dụ `Cash` và `cash` trùng trong cùng owner, nhưng `Ví` và `Vi` khác nhau. Enum/code/hash dùng collation ASCII phân biệt hoa thường; `UNKNOWN` không được lưu vào ledger.

## Bước 2: Hibernate kiểm tra mapping

Các entity ở package module sở hữu bảng:

| Module | Entity |
|---|---|
| user | User |
| auth | AuthSession, RefreshToken |
| wallet | Wallet |
| category | Category |
| transaction | FinancialTransaction |
| saving | SavingsGoal, GoalEntry |
| transfer | Transfer |
| common.idempotency | IdempotencyRequest |

Enum ở module tương ứng. CategoryType và TransactionType tách riêng để category không phụ thuộc ngược vào transaction. Cùng giá trị INCOME/EXPENSE; service sau này kiểm tra category phù hợp giao dịch.

`common/entity` có ba mapped superclass dùng chung metadata: thời điểm tạo; ID BIGINT tự tăng; version và thời điểm cập nhật. Đây không phải bảng riêng. Timestamp kỹ thuật do DB sinh, ánh xạ Instant/UTC; ngày nghiệp vụ dùng LocalDate, còn Clock/quy tắc hôm nay ở service của task sau.

- BigDecimal ↔ DECIMAL(19,0), không qua double. `@Digits` bảo vệ JPA khỏi ghi VND lẻ khiến MySQL làm tròn.
- Enum lưu chuỗi VARCHAR có CHECK; `@JdbcTypeCode(VARCHAR)` giữ đúng schema, không tạo native ENUM ngầm.
- UUID/hash/currency dùng CHAR; JSON response idempotency ánh xạ Map bằng JDBC JSON, không phải chuỗi JSON bị bọc thêm một lớp.
- Liên module dùng scalar ID; FK ở DB giữ liên kết. Không cascade persist/delete hoặc serialize entity ra API.
- `@Version` ở user/wallet/transaction/goal bảo vệ optimistic concurrency; các thao tác tài chính vẫn cần service khóa và kiểm tra bất biến, chưa triển khai ở T03.

`ddl-auto=validate` chỉ kiểm tra entity khớp schema Flyway. Hibernate không tự tạo/sửa bảng.

## Bước 3: tự chạy kiểm thử biệt lập

Mở Docker Desktop, chờ engine sẵn sàng:

```powershell
cd D:\Workspace\DACN2\backend_app
.\mvnw.cmd verify
```

Verify chạy smoke test T01 và `DatabaseMigrationIT` qua Maven Failsafe. Testcontainers tạo MySQL 8.0.36 riêng, không dùng `.env`, không kết nối hoặc reset volume dev. Không bỏ qua tests khi Docker thiếu và không thay MySQL bằng H2.

Xem báo cáo tại `target/surefire-reports/` và `target/failsafe-reports/`. Chỉ `mvnw.cmd test` chưa chạy các test tên IT; dùng verify để kiểm tra đầy đủ T03.

## Bước 4: áp dụng trên database dev và xem bảng

Sau khi hiểu phần trên, bạn chạy như T01:

```powershell
.\start-local.ps1
```

Lần đầu với source T03, app tự áp V1–V4 lên database dev cấu hình trong `.env`, rồi Hibernate validate. Đây là thay đổi schema dev; không cần xóa volume. Phiên triển khai T03 chỉ chạy migration trong Testcontainers, chưa tự áp lên DB dev của bạn.

Ở terminal khác:

```powershell
Invoke-RestMethod http://localhost:8080/actuator/health
docker compose exec mysql mysql -u root -p personal_finance
```

Nhập mật khẩu root cục bộ khi được hỏi, không chép password vào lệnh. Nếu bạn đổi DB_NAME trong `.env`, thay `personal_finance` tương ứng. Trong MySQL:

```sql
SHOW TABLES;
SELECT version, description, success FROM flyway_schema_history ORDER BY installed_rank;
SELECT code, type, label FROM categories ORDER BY type, display_order;
SHOW CREATE TABLE transfers;
SELECT COUNT(*) FROM users;
```

Mong đợi 10 bảng ứng dụng và bảng history, V1–V4 thành công, 11 danh mục; migration không tạo user hoặc giao dịch. Thoát bằng `exit;`, Ctrl+C dừng app. Chạy lại app, lịch sử migration vẫn 4 bản và danh mục không tăng.

## Ranh giới của T03

CHECK/FK không tự bảo đảm cùng owner, goal thuộc SAVINGS active, đủ khả dụng, không rút vượt phân bổ, tính tổng tiền, ngày không ở tương lai hay replay idempotency đúng nghiệp vụ. Các phần đó cần service/transaction/tests ở T04–T09. T03 chưa phải luồng ghi tiền an toàn có thể gọi từ mobile.

Không ghi dữ liệu tài chính bằng SQL thủ công để thay service. Raw SQL có thể khiến DECIMAL làm tròn số lẻ và bỏ qua bất biến nhiều hàng. Hai field response idempotency cho phép cùng NULL để đặt placeholder trong transaction; service T05 phải hoàn tất response trước commit thành công. T03 chỉ kiểm tra hình dạng cặp NULL hoặc response 2xx+JSON.

Bằng chứng chạy và lỗi đã sửa được ghi trong STATE.md/T03_VERIFICATION.md. Chưa kiểm thử trên máy thứ hai hoặc Android; dừng sau T03 để người dùng tự chạy.
