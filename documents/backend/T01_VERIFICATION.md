# T01 — bằng chứng kiểm tra 16/11/2026

Phạm vi: skeleton có sẵn ở `backend_app/`; không tạo lại ứng dụng, không triển khai T02/T03 hoặc module nghiệp vụ.

## Hiện trạng trước sửa

- Boot 3.2.3, Java 21, group com.rinminh, artifact identity-service, main BackendAppApplication ở com.rinminh.backend_app.
- Wrapper 3.3.4 only-script, Maven 3.9.16; Web và starter-test; JPA/MySQL driver bị comment. application.properties chỉ có spring.application.name.
- Có contextLoads test, target từ IDE; không có Git repository nên không có diff/baseline để xác định tác giả từng thay đổi. Không chép đè pom bằng template; giữ main class và Wrapper.

## Lệnh và kết quả

Từ `backend_app` trừ khi ghi khác:

| Lệnh/kiểm tra | Kết quả thực tế |
|---|---|
| `java -version` | PASS: Java 21.0.8 |
| `mvnw.cmd --version` | PASS: Maven 3.9.16 / Java 21.0.8 ngoài sandbox; trong sandbox lỗi truy cập cache Wrapper |
| `docker info --format '{{.ServerVersion}}'` | PASS: daemon 28.3.2 ngoài sandbox; trong sandbox access denied |
| `mvnw.cmd verify` lần đầu | PASS: 3 tests, 0 failure/error/skip, đóng gói executable JAR |
| `start-local.ps1 -DatabaseOnly` | PASS: Compose tạo network/volume/container riêng, MySQL 8.0.36 healthy |
| `start-local.ps1` | PASS: đợi DB healthy, chạy main trên port 8080; gọi health HTTP 200 với status UP và X-Trace-Id; đã dừng app smoke sau kiểm tra |
| Chạy JAR với env cục bộ; gọi health host 8080 | PASS: HTTP 200, body status UP, kết nối DB Compose |
| `verify` sau thêm trace ID | Test PASS nhưng build FAILURE ở repackage: app smoke giữ JAR trên Windows; đã dừng tiến trình đó |
| `mvnw.cmd verify` sau dừng app | PASS: 3 tests, 0 failure/error/skip; đóng gói JAR thành công |
| `python documents/backend/validate_docs.py` từ root | PASS: Markdown/link/UTF-8, XML template, fixtures; không thay thế backend tests |
| `git status --short` ở root và backend_app | Thất bại: không phải Git repository; không tạo commit |

Smoke test thật trong `IdentityServiceApplicationTests`: khởi động HTTP trên port ngẫu nhiên với MySQL Testcontainers 8.0.36, SELECT 1 thành công, DB session UTC, GET health chỉ trả status UP và có X-Trace-Id hợp lệ, `/actuator/env`, `/actuator/health/db`, `/api/v1/wallets` đều bị chặn 403. Không dùng H2, không bỏ qua test khi thiếu Docker.

Log cục bộ (gitignore): `backend_app/target/t01-verify.log` lưu lần build vướng khóa JAR, `t01-verify-final.log` lưu lần chạy cuối, `target/surefire-reports/` lưu kết quả test. Log app smoke ở `target/t01-app*.log`.

## Cảnh báo và giới hạn

- Flyway báo chưa có migration; T03 mới tạo schema nghiệp vụ. Flyway có thể tạo bảng lịch sử kỹ thuật, chưa có bảng tài chính. Hibernate validate hiện chưa có entity để xác nhận schema nghiệp vụ.
- Java 21 cảnh báo agent Mockito/Byte Buddy tải động; test vẫn pass.
- `.env` được tạo cục bộ với credential ngẫu nhiên, không hiển thị secret; volume dev được giữ. Không xóa volume.
- Chưa chạy trên máy thứ hai, Android, staging; chưa có JWT, Swagger/OpenAPI freeze, auth hay API nghiệp vụ. Không đánh đồng health UP với hoàn tất backend.
- Không thay hợp đồng tiền/ID hoặc schema nghiệp vụ. D15 deadline/staging còn OPEN.
- Dừng sau T01 theo yêu cầu; chỉ tiếp tục khi người dùng yêu cầu.
