# T04 — bằng chứng và giới hạn kiểm chứng

Ngày 18/11/2026. Phạm vi: 5 operation auth/profile theo OpenAPI v1.0.0, JSON errors, JWT/session/rotation/revoke và rate limit. Không đổi migrations hoặc shape contract, không triển khai T05.

## File và vai trò

- pom.xml: thêm starter-oauth2-resource-server theo Boot BOM, dùng Spring Security/Nimbus, không thêm JJWT hoặc đổi Boot/Java.
- auth/controller, dto/request, dto/response: 4 endpoint auth, validation theo ký tự/byte UTF-8, TokenResponse che toString.
- auth/service: AuthService facade không transaction, AuthSessionService quản lý transaction/lock/commit, TokenService ký JWT, TokenSecrets random/hash, AuthProperties/RateLimiter cấu hình và quota.
- auth/repository + entity: lookup projection, khóa session/token và cập nhật consumed/revoked/lastUsed, dùng nguyên schema V1.
- user/controller/service/repository/dto: /me lấy principal, tạo/tìm user qua service module; không trả entity/hash. wallet/service/repository chỉ exists phục vụ walletSetupRequired, không có lệnh ví.
- common/config/security/exception: Clock, key/encoder/decoder HS256, stateless filter chain, principal, strict JSON và ApiError thống nhất cho MVC/security. MVC INFO tránh log rejected credential values.
- application.properties/.env.example/start-local.ps1/initialize-auth-secret.ps1: env bắt buộc key, TTL/limits; helper generate key cục bộ không ghi đè/in secret.
- Tests: AuthRateLimiterTest, AuthConfigTest, AuthFlowIT, MutableClock, application-test.properties; thêm profile test và cập nhật expectation 401 của smoke test T01 (theo security contract T04). T03 IT giữ nguyên các kiểm tra schema.
- Contract tooling: implementation-status/descriptions của 5 operation, types regenerate comments; validate-contract theo trạng thái thật và validate-runtime-examples.mjs. Version/payload giữ nguyên 1.0.0.

## Lệnh và kết quả

| Lệnh/kiểm tra | Kết quả thực tế |
|---|---|
| mvnw.cmd -DskipTests package | Compile/package PASS; tests bị skip, không tính là bằng chứng test |
| Docker info ban đầu | Thất bại vì Desktop engine chưa chạy; đã khởi động Desktop với WindowStyle Hidden, Testcontainers sau đó dùng daemon thành công |
| verify lần đầu (t04-verify.log) | Unit/smoke và 33 migration IT chạy; 5 auth test lỗi do HttpURLConnection xử lý POST 401 streaming; đổi test client sang JDK HttpClient, giữ API 401 |
| verify sau đó (t04-verify-final.log) | Còn 1 test log capture lỗi vì gom cả client Map request; sửa phạm vi server và tắt DEBUG client test, không bỏ test log |
| verify hoàn chỉnh trước mở rộng biên (t04-verify-complete.log) | PASS: 9 unit/smoke +45 IT |
| verify với Unicode/HTTP sample (t04-verify-release.log) | PASS: 9 unit/smoke +46 IT; sau đó phát hiện diagnostic MVC DEBUG của request lỗi có thể ghi rejected values, đã bổ sung cấu hình INFO và probe lỗi vào log test |
| verify bảo vệ log (t04-verify-safe.log) | PASS: 55 tests, không lỗi/skip; marker nhạy cảm không xuất hiện trong log |
| verify cuối (t04-verify-delivery.log) | **BUILD SUCCESS: 9 unit/smoke +46 IT =55, 0 failures/errors/skipped**; thêm probe Clock có nanosecond, sessionExpiresAt giữ nguyên sau refresh nhờ căn DATETIME(6) |
| initialize-auth-secret.ps1 | Lệnh trực tiếp bị PowerShell execution policy chặn; chạy bằng powershell.exe -ExecutionPolicy Bypass cho process con PASS. Tạo key local khi thiếu, chạy lại xác nhận giữ nguyên; giá trị không hiển thị |
| npm.cmd run generate / check | PASS: OpenAPI refs/examples, types khớp, tsc strict/noEmit; version frozen 1.0.0 |
| npm.cmd run check:auth-runtime | PASS: 113 response HTTP thực đã che token khớp schemas; đủ register/login/refresh/logout/me |
| python documents/backend/validate_docs.py | PASS cho tài liệu/link/UTF-8/template/fixtures; không thay thế Maven/Node tests |
| git status --short | Thất bại: workspace không phải Git repository; không có diff/commit Git |

## Nội dung đã được chứng minh

- Register chuẩn hóa email/displayName; password không trim, BCrypt hash đúng; duplicate 409; không tự login/tạo ví. Biên 72 UTF-8 bytes/Unicode code point được kiểm tra, 100 emoji tên được nhận nhưng 101 bị từ chối.
- TokenResponse/UserResponse đúng fields và ID string, no-store/no cookie; DB chỉ chứa refresh hash, không token thô. /me lấy user từ principal và walletSetupRequired đổi đúng khi test fixture có ví.
- Sai email/password cùng INVALID_CREDENTIALS; malformed/duplicate/unknown/wrong-typed JSON, validation và query/body injection bị từ chối bằng ApiError không lộ rejected values. Error.traceId bằng X-Trace-Id ở MVC/security/401/403/429.
- JWT sai signature, alg=none, issuer/audience, session không tồn tại hoặc thuộc user khác bị 401. Expiry/skew bằng Clock; JWT mới không vượt session deadline; session không được cộng skew.
- Refresh rotate giữ hạn tuyệt đối, consume token cũ, dùng lại trả REFRESH_REUSE_DETECTED và revoke đã COMMIT. /me bằng access mới sau reuse bị SESSION_REVOKED; logout không ảnh hưởng session khác. Hạn phiên mới được căn microsecond trước persist để DATETIME(6) không làm response sessionExpiresAt thay đổi giữa login/refresh; probe Clock nanosecond PASS.
- Hai HTTP refresh cùng token với barrier và hai connection: đúng một 200 và một 401/reuse; chỉ tạo một token thay thế, session bị revoke. Không mô phỏng bằng hai method trong cùng transaction.
- Rate login/refresh/registration bucket-bound bằng Clock; Retry-After, window reset, thành công reset login failures, key isolation và giới hạn bộ nhớ. Không sleep để test TTL/quota.
- Server logs trong luồng thành công và invalid password/JSON không chứa password hoặc access/refresh thô. DTO/error/config không in secrets; không ghi password vào tài liệu/test HTTP sample.
- Toàn bộ 33 schema tests T03 và 3 health/security smoke vẫn PASS; không sửa/nới migration.

## Chưa kiểm chứng

- Chưa chạy application T04 với volume dev hoặc gửi request tạo tài khoản lên DB dev; HTTP tests dùng MySQL Testcontainers 8.0.36 riêng. Chưa Android/staging/máy thứ hai.
- Chưa benchmark BCrypt cost12; profile test dùng cost4. Chưa tải lớn, limiter nhiều replica hoặc trusted proxy; limiter hiện theo JVM, mất quota khi restart.
- Log probe không thay thế kiểm soát cấu hình nếu operator tự bật lại TRACE/DEBUG payload logging. Giữ MVC INFO như cấu hình đã bàn giao.
- JSON samples là response đã ghi của lần test, token thay bằng chuỗi placeholder trước lưu; checker kiểm tra shape, không kiểm tra mọi response hoặc token đã che.
- Các service tài chính/idempotency, wallet CRUD và ownership từng resource tài chính chưa triển khai. Không đánh dấu T05–T11 hoàn thành.

Checkpoint tại STATE.md; hướng dẫn từng bước tại [T04_AUTH.md](T04_AUTH.md). Dừng sau T04.
