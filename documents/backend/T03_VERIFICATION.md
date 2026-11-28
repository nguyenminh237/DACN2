# T03 — bằng chứng triển khai và kiểm thử

Ngày 18/11/2026, trạng thái **DONE cho migration và mapping T03**. Chưa triển khai T04/service/controller nghiệp vụ. DB dev không được kết nối, reset hoặc migrate trong phiên này; test dùng MySQL biệt lập. API contract vẫn 1.0.0 frozen, không thay payload/status/security đang có.

## File thay đổi

- `backend_app/src/main/resources/db/migration/V1__users_and_auth.sql`: users/auth_sessions/refresh_tokens.
- `V2__wallets_and_categories.sql`: wallets/categories, unique/currency/kind.
- `V3__financial_records.sql`: transactions/savings_goals/goal_entries/transfers/idempotency_requests, FK/CHECK/index.
- `V4__seed_categories.sql`: 7 EXPENSE +4 INCOME, không user hoặc demo tài chính.
- Entity module: user/User; auth/AuthSession/RefreshToken; wallet/Wallet; category/Category; transaction/FinancialTransaction; saving/SavingsGoal/GoalEntry; transfer/Transfer; common.idempotency/IdempotencyRequest.
- 5 enum trong module sở hữu; 3 mapped superclass common/entity cho timestamp kỹ thuật, generated ID, version/updatedAt.
- `backend_app/pom.xml`: thêm Maven Failsafe, version theo Spring Boot parent; không thêm dependency hoặc đổi Boot/Java/MySQL.
- `backend_app/src/test/java/com/rinminh/backend_app/common/persistence/DatabaseMigrationIT.java`: tests MySQL mới. Giữ smoke test T01, không thêm profile skip hoặc H2.
- STATE/TASKS/DECISIONS/DATABASE/SETUP/ARCHITECTURE/PROJECT_CONTEXT/README/TEST_PLAN/API_CHANGELOG và T03_DATABASE hướng dẫn cách chạy/giới hạn.

## Lệnh và kết quả thực tế

| Lệnh | Kết quả |
|---|---|
| docker info --format '{{.ServerVersion}}' lúc đầu | Thất bại: Docker Desktop engine chưa có named pipe |
| Khởi động Docker Desktop executable, WindowStyle Hidden | Đã thực hiện; lần docker info sau trả 28.3.2 |
| mvnw.cmd verify lần đầu | BUILD FAILURE: 3 smoke PASS; 30 IT có 22 failure do assertion đếm FK và sai loại exception CHECK; migration/Hibernate và roundtrip đã chạy qua |
| mvnw.cmd verify sau sửa tests | **BUILD SUCCESS**, 3 smoke +33 IT, **0 failures/errors/skipped**, khoảng 49 giây |
| npm.cmd run check trong documents/backend/contracts | PASS: contract frozen v1.0.0, examples/types/TypeScript không thay đổi |
| python documents/backend/validate_docs.py từ root | PASS: Markdown/link/UTF-8/POM template/fixtures; không phải thay thế backend tests |
| git status --short | Thất bại: workspace không phải Git repository; không có Git diff/commit |

Log local trong target (gitignore): `t03-verify.log` lần đầu, `t03-verify-final.log` lần cuối. Báo cáo: `target/surefire-reports/com.rinminh.backend_app.IdentityServiceApplicationTests.txt` (3/0/0/0) và `target/failsafe-reports/com.rinminh.backend_app.common.persistence.DatabaseMigrationIT.txt` (33/0/0/0).

## Các bằng chứng quan trọng

- Flyway tạo schema trên database trống ở cả smoke và IT; V1–V4 đều thành công. Migrate lần hai chạy 0 migration, checksum/history giữ nguyên; seed đúng 11 codes/labels tiếng Việt và không trùng.
- Spring Boot khởi tạo EntityManagerFactory với ddl-auto=validate thành công; metamodel đủ 10 entity. Không đổi sang update/create để che sai mapping.
- FK đúng đủ 11 tên, DELETE/UPDATE RESTRICT; thử orphan và xóa cha có lịch sử bị từ chối. Có kiểm tra thứ tự cột các index phục vụ queries và unique scope.
- CHECK từ chối UNKNOWN/TRANSFER trong transaction, enum chữ thường, currency sai, số tiền 0/âm/NULL, version âm, hai đầu transfer trùng, boolean sai và response idempotency không thành cặp hợp lệ.
- Unique email/tên ví case-insensitive, phân biệt dấu tiếng Việt; cùng tên ví/key idempotency ở hai owner khác nhau được chấp nhận. Refresh hash unique và session FK được kiểm tra.
- Roundtrip tất cả entity; tiền 9007199254740993 và giới hạn DECIMAL19 không mất độ chính xác, date giữ ngày, Instant microsecond/UTC đúng, enum string, nullable fields và JSON response là object, không double encode. JPA @Digits từ chối VND lẻ trước SQL.
- Optimistic version: hai persistence context đọc cùng version; writer đầu tăng version thành công, writer sau bị stale. Đây là kiểm tra mapping @Version, chưa phải test cạnh tranh chi tiền hoặc khóa ví.
- Lỗi test đầu đã sửa ở assertion: thiết kế có 11 FK (không phải 12), MySQL CHECK 3819/HY000 được Spring bọc UncategorizedSQLException. Tests sau kiểm tra mã SQLException cụ thể 3819/1048/1264/1062/1451/1452. Không nới/sửa migration sau lần áp dụng đầu để hợp thức hóa kết quả.

## Giới hạn và điểm dừng

- Chưa tự áp lên DB dev, chưa kiểm tra máy thứ hai, staging/Android. Người dùng có thể chạy start-local.ps1 để áp V1–V4, xem [T03_DATABASE.md](T03_DATABASE.md).
- Migration đã áp là bất biến; thay đổi tiếp theo bằng migration mới. Không xóa volume/history hoặc tự repair checksum.
- CHECK/FK chỉ kiểm tra từng hàng/tham chiếu, chưa bảo đảm owner/SAVINGS/active, balance/available, release không vượt net, rollback đa bước, idempotency nghiệp vụ, ngày hiện tại/giới hạn input. Chưa tuyên bố hoàn tất các test tài chính P0.
- Auth chưa chạy dù đã có bảng/session/token entity. Không seed credential thật, không đọc/in .env. Không có API trả entity trực tiếp.
- Không tạo repository/service/interface rỗng; các task dùng dữ liệu sau sẽ bổ sung thao tác qua module sở hữu. Không tự chọn lại các đề xuất D11/D12.
- Dừng sau T03 theo yêu cầu để người dùng tự chạy và hiểu; không bắt đầu T04.
