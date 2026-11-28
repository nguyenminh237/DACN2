# Xác thực và phiên mobile

D05 và D12 đã xác nhận. T04 triển khai 5 operation auth/profile, JWT/session/rotation/revocation và rate limit; xem [T04_AUTH.md](T04_AUTH.md) để tự chạy và [bằng chứng](T04_VERIFICATION.md). Chưa có API tài chính hoặc staging.

## Đăng ký và đăng nhập

- Register: displayName 1–100 ký tự, email tối đa 254 chuẩn hóa trim/lowercase, mật khẩu ≥8 ký tự và ≤72 byte UTF-8 (giới hạn BCrypt). Không trim hoặc lowercase mật khẩu.
- Email trùng → 409 EMAIL_ALREADY_EXISTS. Đăng ký trả user, chưa tự cấp token.
- Login sai email/mật khẩu → cùng 401 INVALID_CREDENTIALS, không tiết lộ user tồn tại.
- BCrypt work factor mặc định 12 đã được người dùng xác nhận tại T04; cần đo latency ở môi trường chạy. Test profile dùng cost4 để kiểm tra hành vi nhanh.
- Rate limit login/refresh tại ứng dụng hoặc proxy; T04 phải ghi rõ cơ chế và ngưỡng, không chỉ ghi “có bảo mật”.

## Access token

JWT ký bằng HS256 qua Spring Security/Nimbus; không tự viết thuật toán JWT, không thêm JJWT song song.
Secret tối thiểu 32 byte ngẫu nhiên, từ biến môi trường; không có secret mặc định.
Claim: sub=userId dạng chuỗi, sid=sessionId, iss=personal-finance-api, aud=personal-finance-mobile, iat, exp, jti.
TTL mặc định 15 phút; clock skew 30 giây, đã xác nhận tại T04 và đổi được qua env. Kiểm tra chữ ký HS256 allowlist, issuer/audience, exp/iat/nbf, sub/sid/jti. Issuer dự án là chuỗi personal-finance-api, không yêu cầu nó là URL. Access expiry không vượt session deadline; Clock được inject để kiểm thử.

Mỗi request được bảo vệ phải kiểm tra sid còn active trong auth_sessions (đúng user, chưa expired/revoked). Đây là quyết định giúp logout vô hiệu access token ngay, thay vì chỉ chờ exp; có thêm một lần đọc DB. Không cache trạng thái phiên ở MVP.

## Refresh token

Opaque random 32 byte trở lên, base64url. Chỉ lưu SHA-256 hash trong refresh_tokens; token thô chỉ trả một lần. Session hết hạn tuyệt đối sau 7 ngày từ login; rotate không gia hạn quá mốc đó.

Refresh:
1. Hash token gửi lên, xác định session; khóa session rồi khóa token.
2. Nếu session expired/revoked: 401 SESSION_EXPIRED/SESSION_REVOKED.
3. Nếu token đã consumed: revoke session, trả 401 REFRESH_REUSE_DETECTED.
4. Token chưa dùng: đánh dấu consumed, tạo token mới cùng session, trả access mới và refresh mới.
5. Lưu thay đổi nguyên tử; nếu phát hiện reuse, phải COMMIT việc revoke rồi mới trả lỗi, không throw khiến transaction rollback và phục hồi phiên.

Không xóa consumed token ngay: cần giữ để phát hiện reuse trong tuổi thọ session. Không log raw token.

Mobile chỉ chạy một refresh request tại một thời điểm (single-flight). Request khác chờ kết quả. Nếu refresh đã commit nhưng response bị mất, gửi lại token cũ có thể bị coi là reuse; bản MVP yêu cầu đăng nhập lại, không tự retry refresh mù quáng.

## Logout

POST /auth/logout, Bearer access hiện tại, revoke session trong DB. Sau commit mọi request của session đó bị từ chối. Mobile luôn xóa token local dù mạng lỗi; nếu server chưa nhận logout thì không được tuyên bố phiên server đã bị thu hồi. Access đã hết hạn: refresh để lấy access mới trước logout, hoặc xóa local và ghi nhận chưa xác nhận revoke server.

MVP logout chỉ thiết bị/phiên hiện tại, không logout tất cả thiết bị. Mỗi login mới tạo session riêng.

## Cấu hình HTTP

API mobile dùng Authorization: Bearer, không auth cookie, không HTTP session. CSRF chỉ tắt trong cấu hình stateless này; nếu thêm cookie/browser auth phải đánh giá lại. CORS allowlist dành cho client web/Swagger khi cần; native mobile không dùng CORS như browser.

Trả JSON error giống các controller kể cả lỗi trong SecurityFilterChain. Không trả HTML redirect login.

## Rate limit T04 và giới hạn triển khai

Đã triển khai fixed-window 60 giây bằng Clock trong bộ nhớ JVM: login5 failures/phút/IP+email, refresh30/phút/session; unknown refresh theo IP30/phút, register5/phút/IP. Login dự trữ lượt trong lúc BCrypt và reset khi thành công. Tất cả ngưỡng/config max bucket đổi qua env, 429 có Retry-After. Bucket key không chứa token thô, không tin X-Forwarded-For; restart reset quota, chưa hỗ trợ limiter đa replica/trusted proxy.

T04 chỉ đọc wallet tồn tại cho /me qua WalletSetupService, không triển khai T05. Không thay schema/migration; reuse revoke commit trước facade trả lỗi. MVC log INFO và DTO/config toString che credential; không bật lại payload DEBUG khi thử auth.
