# Môi trường và chạy backend T01–T10

Checkpoint T11 — 28/11/2026: **backend local và demo Docker PASS; T11 IN_PROGRESS**, chưa URLstaging/Android. Fullverify215tests không lỗi/skip; demo63HTTPresponses phủ31operations khớp contract1.1.0. Sửa doublecount rate limit đăng ký, thêm regression; chuẩn bị Postman31request và demo2user riêng. Xem [T11_HANDOFF.md](T11_HANDOFF.md), [T11_VERIFICATION.md](T11_VERIFICATION.md) và STATE.md. Người dùng chưa chọn server và xác nhận chưa có Android sẵn; D15 cònOPEN. Các checkpoint trước là lịch sử.

Checkpoint T10 bổ sung Groq (28/11/2026): đã thêm adapter **STT → LLM → bản nháp**, chọn `VOICE_PROVIDER=groq` và API key cục bộ để dùng; mặc định vẫn `stub`503. Giữ contract1.1.0/WAV PCM16 mono16kHz/30giây/10MiB. Test HTTP upstream giả đã PASS; **chưa gọi Groq Cloud thật/Android/staging**. Xem [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md) và STATE.md. Các checkpoint stub trước là lịch sử. Không làm T11.

Checkpoint hiện hành T10 (28/11/2026): **adapter + stub503 đã hoàn thành backend local; chưa tích hợp STT/NLP/LLM thật**. Người dùng chọn WAV PCM16 mono16kHz/30giây/10MiB. Contract1.1.0 giữ shape;30operation trước T10 và1voice stub. Verify199tests PASS. Xem [T10_VOICE.md](T10_VOICE.md), [T10_VERIFICATION.md](T10_VERIFICATION.md), STATE.md. Các checkpoint trước là lịch sử; dừng sau T10, không làm T11.

Checkpoint hiện hành T09 (28/11/2026): overview và báo cáo tháng/category đã triển khai backend local, contract1.1.0 giữ shape;30operation implemented/1voice planned. Verify176tests PASS. Xem [T09_REPORTS.md](T09_REPORTS.md), [T09_VERIFICATION.md](T09_VERIFICATION.md) và STATE.md. Các checkpoint cũ bên dưới là lịch sử; chưa Android/staging/dev flow. Dừng sau T09.

Lịch sử T08 restore (trước T09): contract1.1.0 bổ sung khôi phục goal theo yêu cầu28/11/2026; xem [T08_RESTORE.md](T08_RESTORE.md). Trạng thái hiện hành là checkpoint T09 ở đầu tài liệu.

Backend thực tế ở `backend_app/`. Không tạo ứng dụng mới hoặc chép template lên pom hiện có.

Checkpoint T08 (27/11/2026): thêm7 operation saving, tổng27 operation; cách test tại [T08_SAVING.md](T08_SAVING.md), [T07_TRANSFERS.md](T07_TRANSFERS.md), [T06_TRANSACTIONS.md](T06_TRANSACTIONS.md), [T05_WALLETS.md](T05_WALLETS.md). Không migration mới, không xóa volume; helper -Port8081 vẫn dùng (`-Port 8081`). Verify PASS153 tests trên MySQL biệt lập; không tự ghi thử lên dev. Android/staging chưa kiểm chứng; các đoạn bằng chứng cũ bên dưới giữ lịch sử.

## Stack và file cấu hình

- Spring Boot **3.2.3**, Java **21**, Maven Wrapper hiện có **3.9.16** (wrapper 3.3.4, only-script). Không cần cài Maven toàn cục.
- Main `com.rinminh.backend_app.BackendAppApplication`; artifact `identity-service` được giữ theo ứng dụng người dùng tạo, không phải microservice riêng.
- `pom.xml`: Web, Validation, JPA, Security, OAuth2 Resource Server/Jose, Actuator, MySQL driver, Flyway và test/Testcontainers theo Boot BOM; springdoc UI2.5.0 đọc contract frozen được đóng gói bởi Maven. Không JJWT, không đổi Boot/Java.
- `application.properties`: DB từ env, ddl-auto=validate, open-in-view=false, Flyway bật; JDBC/Hibernate/DB session UTC; upload 10MB/request 11MB. Không có credential mặc định trong code.
- `compose.yml`: MySQL **8.0.36**, user ứng dụng riêng, named volume, healthcheck thực hiện SELECT 1; chỉ bind loopback host port **3307**.
- `.env.example`: placeholder; `.env` và log bị gitignore. Spring Boot không tự nạp `.env`; script dưới nạp biến vào process rồi chạy app.
- `common/config/SecurityConfig`: GET health/docs và POST register/login/refresh public; GET /me, POST logout,6 wallet/category,5 thu/chi,3 transfer/activity và8 saving (có restore) yêu cầu JWT+session active. POSTvoice nay yêu cầuJWT và mặc định503; transfer detail/PATCH/DELETE vẫn deny. Không user/password mặc định hoặc auth cookie/HTTP session.
- `RequestLoggingFilter`: server tạo X-Trace-Id, log method/status/thời lượng; không log URL, query, header hay body.
- `common/exception/GlobalExceptionHandler` và SecurityErrorHandler trả ApiError thống nhất; không trả rejected values/SQL/stack trace. MVC INFO để không log credential qua diagnostic lỗi.
- Test hiện có được mở rộng thành smoke test ứng dụng thật với MySQL Testcontainers, health và quyền truy cập.

## Khởi động trên Windows PowerShell

Mở Docker Desktop, chờ engine sẵn sàng, rồi từ thư mục dự án:

```powershell
cd D:\Workspace\DACN2\backend_app
java -version
.\mvnw.cmd --version
```

Phiên T01 đã tạo `.env` cục bộ với mật khẩu ngẫu nhiên, không ghi giá trị vào tài liệu. Trên máy mới, nếu chưa có file:

```powershell
Copy-Item .env.example .env
```

Sửa hai placeholder mật khẩu trong `.env` bằng editor. Dùng các dòng KEY=value thuần, không thêm dấu nháy hoặc lệnh PowerShell. Không commit `.env`. Nếu đổi DB_NAME/DB_PORT, sửa DB_URL tương ứng. Chạy:

```powershell
.\start-local.ps1
```

Script nạp `.env` vào process, chạy `docker compose up -d --wait mysql`, rồi `mvnw.cmd spring-boot:run`. Nếu máy chặn script chưa ký, chỉ bỏ chặn cho process terminal hiện tại trước khi chạy:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
```

Từ T04 bắt buộc key JWT. Phiên triển khai đã tạo key trong .env nếu thiếu, giữ nguyên key hợp lệ đã có. Trên máy mới, trước khi chạy app:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\initialize-auth-secret.ps1
```

Helper tạo >=32 byte ngẫu nhiên và ghi Base64 vào .env được ignore, không in hoặc ghi đè key hợp lệ. Không copy key public ở application-test.properties sang môi trường dev. Tất cả TTL/issuer/audience/rate-limit env có mẫu trong .env.example; xem [hướng dẫn auth](T04_AUTH.md). Có thể chạy start-local.ps1 bằng cùng cách powershell.exe -ExecutionPolicy Bypass nếu không muốn đổi policy terminal hiện tại.

Ở terminal thứ hai:

```powershell
Invoke-RestMethod http://localhost:8080/actuator/health
docker compose ps
```

Mong đợi status **UP** (HTTP 200, raw JSON `{"status":"UP"}`), MySQL **healthy**. Auth/profile/wallet/category/transaction/transfer/activity/saving đã mở; voice mở default503stub, chưa provider thật. Thiếu token protected path trả401; token hợp lệ nhưng route chưa được phép trả403, đều ApiError JSON. Swagger tại http://localhost:8080/swagger-ui/index.html hoặc port đã chọn; xem [hướng dẫn test](SWAGGER_TEST.md).

Ctrl+C dừng app. Dừng MySQL bằng `docker compose stop mysql`; volume vẫn giữ dữ liệu. Không dùng `down -v` để khởi động thường ngày. Khi volume đã khởi tạo, đổi password trong `.env` không tự đổi password trong MySQL; giữ credential ban đầu hoặc thực hiện đổi mật khẩu DB có chủ đích.

## Lỗi cổng8080 đang được sử dụng

Nếu log có `Web server failed to start. Port 8080 was already in use.`, MySQL/Flyway có thể đã kết nối/validate xong nhưng HTTP server chưa khởi động. Dừng lần chạy cũ bằng Ctrl+C ở đúng terminal hoặc Stop trong IDE, rồi chạy lại; không tự kill mọi process Java và không xóa database.

Từ27/11/2026, start-local.ps1 kiểm tra cổng trước khi chạy Compose/Maven, không dừng tiến trình đang nghe. Có thể chọn cổng khác:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

Mở http://localhost:8081/swagger-ui/index.html và kiểm tra http://localhost:8081/actuator/health. Không tiếp tục gọi8080 nếu app mới chạy8081. MySQL vẫn dùng port3307. Mặc định HTTP8080; -Port có ưu tiên cao hơn SERVER_PORT trong .env/process, SERVER_PORT được dùng khi không truyền -Port. Port phải1..65535. -DatabaseOnly bỏ qua kiểm tra cổng HTTP.

Tham số cổng được chuyển thành `-Dspring-boot.run.arguments=--server.port=...`, không sửa application.properties hoặc contract. Preflight chỉ kiểm trạng thái tại thời điểm gọi, không giữ chỗ cổng trong lúc Maven build. Chưa benchmark hay thay đổi Java/API trong bản sửa này.

## Kiểm tra

```powershell
.\mvnw.cmd verify
```

Docker bắt buộc: Testcontainers tạo MySQL riêng, không dùng credential/volume dev. Không skip khi Docker thiếu; không thay bằng H2. Báo cáo tại `target/surefire-reports/`. Build jar tại `target/identity-service-0.0.1-SNAPSHOT.jar`.

Chỉ chạy DB khi cần:

```powershell
.\start-local.ps1 -DatabaseOnly
```

Chạy trong IDE: chọn Java 21 và main class hiện có; đặt DB_URL, DB_USERNAME, DB_PASSWORD trong cấu hình Run mà không đưa vào file versioned. DB_URL host mẫu: `jdbc:mysql://localhost:3307/personal_finance?connectionTimeZone=UTC&forceConnectionTimeZoneToSession=true`. Nếu app sau này chạy trong Compose network thì host là `mysql:3306`.

T03 có V1–V4: lần khởi động kế tiếp sẽ áp migration còn thiếu vào DB dev, seed 11 danh mục rồi Hibernate validate 10 entity. Không cần reset volume; không sửa migration đã áp dụng. Xem [hướng dẫn database T03](T03_DATABASE.md) để xem bảng/history và hiểu giới hạn. JWT/issuer/audience/TTL/CORS/provider env chỉ được cấu hình khi task tương ứng dùng chúng.

Maven Failsafe đã được cấu hình trong pom để chạy DatabaseMigrationIT tại verify. `mvnw.cmd test` chỉ chạy smoke tests; `mvnw.cmd verify` chạy thêm kiểm tra migration/constraints/JPA trên MySQL biệt lập.

## Bằng chứng và giới hạn

T02 có bộ công cụ Node riêng ở documents/backend/contracts; không phải dependency backend và không cần Docker. Xem [hướng dẫn contract](contracts/README.md) để chạy npm.cmd ci và npm.cmd run check.

Xem STATE.md và T01_VERIFICATION.md cho lệnh, kết quả, log và giới hạn kiểm chứng. Đã xác nhận trên máy hiện tại; chưa chạy trên máy thứ hai hoặc mobile/staging.

T10: application.properties có VOICE_TIMEOUT_MILLIS=10000 và VOICE_MAX_CONCURRENT_REQUESTS=2 (mẫu trong .env.example); không cần secret/provider config để chạy stub. Tomcatdrain12MiB bounded giúp nhậnJSON413 cho upload bị từ chối; acceptance vẫn10MiBfile/11MiBrequest. Cách test WAV/503: T10_VOICE.md. Không bật mockprovider qua env.
