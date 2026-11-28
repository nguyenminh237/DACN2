# T04 — hiểu và tự kiểm tra đăng nhập/phiên

Đã triển khai 5 operation theo contract v1.0.0: register, login, refresh, logout, GET /me. Chưa có API quản lý ví/thu chi; T05 chưa bắt đầu. Không đổi migration V1–V4.

## Luồng từng bước

1. **Register**: trim displayName, trim/lowercase email; giữ nguyên password, tối thiểu 8 Unicode code point, tối đa 72 byte UTF-8. UserService ghi BCrypt hash và trả UserResponse (ID string). Không tự login hoặc tạo ví. Email trùng trả 409 EMAIL_ALREADY_EXISTS.
2. **Login**: đối chiếu hash ngoài transaction ghi DB; sai email/password cùng 401 INVALID_CREDENTIALS. Thành công tạo session và refresh token; trả JWT access + refresh opaque ngẫu nhiên 32 byte. DB chỉ lưu SHA-256 của refresh, không lưu token thô/JWT.
3. **Request được bảo vệ**: decoder chỉ nhận HS256, kiểm tra chữ ký, issuer, audience, exp/iat/nbf và sub/sid/jti. Sau đó kiểm tra session trong DB có đúng user, chưa hết hạn/thu hồi. Không cache trạng thái session. Principal chỉ chứa userId/sessionId; /me không nhận owner từ client.
4. **Refresh**: tìm token bằng hash qua projection; khóa session trước, token sau. Consume token cũ và tạo token mới trong một transaction. Không kéo dài hạn session ban đầu. Nếu token cũ đã consumed, service trả kết quả lỗi sau khi COMMIT revoke; facade mới ném 401 REFRESH_REUSE_DETECTED. Không throw bên trong transaction khiến revoke bị rollback.
5. **Logout**: Bearer hiện tại, không body; khóa và revoke đúng phiên, commit rồi trả 204 không body. Request tiếp theo của phiên đó bị từ chối; phiên đăng nhập khác vẫn hoạt động.

READY/voice, thao tác tài chính và liên kết ngân hàng không thuộc T04. GET /me đọc trạng thái có ví qua WalletSetupService/WalletRepository tối thiểu; không mở API tạo/list ví T05. walletSetupRequired=false khi đã có ví của chính user.

## Cấu hình đã xác nhận

| Biến môi trường | Mặc định |
|---|---|
| JWT_SECRET_BASE64 | Bắt buộc key ngẫu nhiên >=32 byte sau decode; không có default production |
| JWT_ISSUER / JWT_AUDIENCE | personal-finance-api / personal-finance-mobile |
| ACCESS_TOKEN_TTL_SECONDS | 900 (15 phút) |
| SESSION_TTL_SECONDS | 604800 (7 ngày từ login, không gia hạn khi refresh) |
| JWT_CLOCK_SKEW_SECONDS | 30 cho JWT; không kéo dài session deadline |
| BCRYPT_COST | 12; chưa benchmark tải/latency trên staging |
| LOGIN_FAILURES_PER_MINUTE | 5 theo remote IP + email đã chuẩn hóa |
| REFRESH_REQUESTS_PER_MINUTE | 30 theo session; token không biết áp 30 theo IP |
| REGISTER_REQUESTS_PER_MINUTE | 5 request đăng ký/phút/IP (cấu hình bổ sung chống tạo tài khoản hàng loạt) |
| AUTH_RATE_LIMIT_MAX_KEYS | 10000 bucket đang hoạt động |

Limiter fixed window 60 giây trong bộ nhớ một JVM, dùng Clock. Login dự trữ một lượt trước BCrypt (tính cả đang xử lý), thành công reset bucket, thất bại giữ lượt; lượt tiếp theo khi hết quota trả 429 với Retry-After. Bucket hết hạn được dọn; đầy bộ nhớ giới hạn thì từ chối key mới thay vì đẩy bucket đang chặn ra ngoài. Không dùng X-Forwarded-For do client gửi; chưa cấu hình trusted proxy. Restart mất quota; nhiều replica chưa có limiter phân tán.

Các endpoint dùng Bearer, không cookie/session HTTP; CSRF chỉ tắt cho cấu hình stateless này. Public register/login/refresh/health không xử lý access token đính kèm để refresh vẫn dùng được khi access đã hết hạn. Response auth không cache. DTO/auth config toString được che; MVC log giữ INFO để exception validation không in rejected password. RequestLoggingFilter vẫn ghi method/status/duration/trace ID, không body/header.

## Khởi động cục bộ

Phiên T04 đã tạo key JWT trong .env nếu chưa có và kiểm tra chạy lại giữ nguyên key; không hiển thị giá trị. Trên máy mới, sau khi cấu hình DB trong .env:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\initialize-auth-secret.ps1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1
```

ExecutionPolicy chỉ áp cho process con, không đổi policy hệ thống. Helper không ghi đè key hợp lệ đã có, không in key hoặc nội dung .env. Test profile/key test không nằm trong runtime JAR. Không copy key test sang .env.

Script start đợi MySQL healthy rồi chạy app. Nếu bạn chưa chạy source T03 trước đó, Flyway sẽ áp V1–V4 còn thiếu vào DB dev; không xóa volume. T04 không tự chạy app lên volume dev trong phiên triển khai; toàn bộ HTTP test đã chạy trên Testcontainers.

## Tự thử bằng PowerShell ở terminal thứ hai

Chọn email chưa đăng ký để thử register. Nhập password qua prompt, không ghi vào lịch sử lệnh; các biến token được giữ trong bộ nhớ, không in ra terminal.

```powershell
$api = 'http://localhost:8080/api/v1'
$email = Read-Host 'Email thử nghiệm'
$secure = Read-Host 'Password (ít nhất 8 ký tự, tối đa 72 byte UTF-8)' -AsSecureString
$password = [System.Net.NetworkCredential]::new('', $secure).Password

$user = Invoke-RestMethod -Method Post -Uri "$api/auth/register" -ContentType 'application/json; charset=utf-8' -Body (@{
    displayName = 'Người thử'; email = $email; password = $password
} | ConvertTo-Json)
$user | Select-Object id, displayName, email, walletSetupRequired

$tokens = Invoke-RestMethod -Method Post -Uri "$api/auth/login" -ContentType 'application/json; charset=utf-8' -Body (@{
    email = $email; password = $password
} | ConvertTo-Json)
$me = Invoke-RestMethod -Uri "$api/me" -Headers @{ Authorization = "Bearer $($tokens.accessToken)" }
$me | Select-Object id, displayName, email, walletSetupRequired

$oldRefresh = $tokens.refreshToken
$tokens = Invoke-RestMethod -Method Post -Uri "$api/auth/refresh" -ContentType 'application/json; charset=utf-8' -Body (@{
    refreshToken = $oldRefresh
} | ConvertTo-Json)

Invoke-RestMethod -Method Post -Uri "$api/auth/logout" -Headers @{ Authorization = "Bearer $($tokens.accessToken)" }
```

Mong đợi register 201, login/me/refresh 200, logout 204 không body. Gọi /me bằng access vừa logout sẽ trả 401 SESSION_REVOKED. Token được giữ trong biến, không chạy `$tokens` riêng hoặc đưa vào ảnh/log.

Muốn kiểm tra reuse: sau refresh, trước logout, gửi lại oldRefresh một lần. Mong đợi 401 REFRESH_REUSE_DETECTED; access/refresh mới của cùng session cũng bị thu hồi. Login lại để có phiên mới. Mobile phải single-flight refresh và không retry mù quáng token cũ sau timeout/mất response.

## Tự chạy kiểm thử tự động

```powershell
cd D:\Workspace\DACN2\backend_app
.\mvnw.cmd verify
cd ..\documents\backend\contracts
npm.cmd run check
npm.cmd run check:auth-runtime
```

Cần Docker cho verify. Test profile dùng BCrypt cost 4 để kiểm tra hành vi nhanh, production/default vẫn 12. MutableClock kiểm tra TTL/skew/session/rate windows, không chờ thời gian thật. Database test biệt lập, không đọc credential hoặc reset volume dev.

check:auth-runtime đọc mẫu response HTTP đã che token do AuthFlowIT xuất vào target/t04-http-examples.json, kiểm tra schema của cả 5 operation so với OpenAPI frozen. Phải chạy verify trước để có mẫu hiện tại. Nó không kiểm tra tất cả response có thể xảy ra hoặc thay thế các test nghiệp vụ.

## Giới hạn hiện tại

Chưa gọi từ Android, chưa deploy staging, chưa benchmark BCrypt 12 hoặc nhiều replica/proxy. Chưa có password reset/email verification, logout mọi thiết bị hoặc chức năng ví. Dừng sau T04 để người dùng tự chạy và hiểu trước khi làm T05.
