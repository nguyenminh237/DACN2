# T11 — Kiểm thử và bàn giao demo

Backend thực tế: `backend_app/`. Contract1.1.0, Spring Boot3.2.3/Java21/MySQL8.0.36. Phiên T11 kiểm thử backend, đóng gói demo local, cung cấp request và checklist mobile. **Chưa có URL công khai; người dùng xác nhận chưa có Android sẵn để kiểm thử. T11 chưa đủ điều kiện DONE toàn bộ.** Bằng chứng tại [T11_VERIFICATION.md](T11_VERIFICATION.md); kết quả mới nhất ở [STATE.md](STATE.md).

## Deploy là gì và hiện cần làm gì?

Deploy là đặt backend lên máy chủ để nhóm có URL dùng chung, độc lập với việc laptop của bạn có đang bật hay không. Docker là cách đóng gói/chạy ứng dụng; chạy Docker trên laptop vẫn là local, không tự thành server Internet. Hiện nhóm chưa chọn server, domain hoặc người vận hành; D15 còn OPEN. Không bắt buộc thuê server để bắt đầu làm frontend.

Bạn có thể tiếp tục cách đang quen:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

Health: http://localhost:8081/actuator/health. Swagger: http://localhost:8081/swagger-ui/index.html. Cách này dùng `.env` và database dev đã có. Bước demo Docker bên dưới là lựa chọn tạo môi trường riêng để bàn giao/test; không thay thế bắt buộc lệnh này.

## Demo Docker riêng, không dùng dữ liệu dev

Mở Docker Desktop. Từ `backend_app`, tạo file cấu hình riêng bằng Python có sẵn:

```powershell
python tools/init_demo.py
```

Lệnh tạo `.env.demo` với password/JWT ngẫu nhiên, chỉ in trạng thái, không đọc/ghi `.env`. File đã tồn tại thì giữ nguyên và báo dừng. Không copy đè `.env` đang dùng. `.env.demo` và `target/` bị ignore; `.env.demo.example` là mẫu công khai.

Build/kiểm tra rồi chạy app + MySQL:

```powershell
.\mvnw.cmd verify
docker compose --env-file .env.demo -f compose.demo.yml build app
docker compose --env-file .env.demo -f compose.demo.yml up -d --wait
docker compose --env-file .env.demo -f compose.demo.yml ps
```

`Dockerfile` nhận JAR đã build tại target, dùng JRE21 và user10001 không phải root. Build context chỉ cho Dockerfile/JAR, không gửi `.env`, source hoặc các file credential vào image. Runtime filesystem read-only, `/tmp` riêng cho JVM/multipart; healthcheck GET health, app đợi MySQL healthy. Không đóng gói Maven/cache/source vào runtime.

Compose project mặc định `dacn2-demo`, volume `dacn2-demo_demo_mysql_data`, app bind `127.0.0.1:8082`, MySQL chỉ ở network nội bộ, không publish3306/3307. Project/volume khác `dacn2-backend` của dev. Cổng8082 bận thì sửa DEMO_PORT trong `.env.demo`. Lần đầu cần mạng tải image/dependencies. Không tăng version Boot/database hoặc sửa migration.

Sau khi healthy:

```powershell
Invoke-RestMethod http://localhost:8082/actuator/health
python tools/demo_smoke.py --base-url http://127.0.0.1:8082
```

Smoke **ghi dữ liệu demo** qua API: tạo hai tài khoản mới mỗi lần chạy, không xóa/reset database hoặc tái sử dụng tài khoản người dùng. Không chạy tùy tiện lên dữ liệu thật. Password sinh ngẫu nhiên và chỉ lưu local ở `target/t11-demo/<run-id>/credentials.json`; mở bằng editor để lấy tài khoản A/B rồi login Swagger. Không in/chia sẻ file này hoặc export collection chứa token thật.

Kết quả tại `summary.json`, `http-examples.json` cùng thư mục và `target/t11-http-examples.json`. Evidence che access/refresh token và transcript, không chứa request password/audio. Nếu fail, summary.passed=false, dữ liệu đã tạo vẫn giữ để rà; sửa lỗi rồi chạy lại tạo cặp tài khoản mới. Đợi ít nhất60giây nếu bị429 đăng ký vì nhiều lần chạy liên tiếp; không nới hoặc tắt rate limit.

Fixture A sau khi smoke PASS:

| Dữ liệu | Kết quả |
|---|---|
| Số dư ban đầu BIDV/MB/Tiền mặt | 300000/500000/200000, tổng1000000 |
| Khoản chi còn hiệu lực | FOOD50000; bản CRUD thử đã xóa mềm |
| Transfer MB→Tiết kiệm | 100000; không tính thu/chi |
| Goal đã archive rồi restore | currentAmount30000, walletId SAVINGS giữ nguyên |
| Tổng cuối | balance950000, allocated30000, available920000 |
| Báo cáo tháng | income0, expense50000, net-50000 |
| Tài khoản B | Ví riêng20000; không xem được ID ví/transaction/goal của A |

Script còn kiểm retry cùng key không ghi thêm, khác payload409, staleversion409, overspend/close/archivenonzero409, refreshreuse/revocation/logout. Kết thúc phiên A bị revoke bởi testreuse, B logout; tài khoản vẫn dùng được khi login lại bằng credential local.

Tắt demo khi không dùng, giữ database:

```powershell
docker compose --env-file .env.demo -f compose.demo.yml stop
```

Khởi động lại bằng `up -d --wait`. Muốn bộ demo sạch, chạy smoke tạo hai tài khoản mới. Không cần xóa volume. Đổi password `.env.demo` khi volume đã khởi tạo không tự đổi mật khẩu trong MySQL; giữ file cấu hình tương ứng. Migration đã áp không sửa; trước cập nhật môi trường có dữ liệu cần backup và kiểm tra restore riêng, phiên này chưa diễn tập backup/restore.

## Swagger và Postman cho frontend

Swagger demo: http://localhost:8082/swagger-ui/index.html. Login A/B bằng credential local, Authorize bằng accessToken; không đưa Groq key vào Authorize.

Import `backend_app/backend.postman_collection.json` vào Postman. Collection có31request từ OpenAPI, không kèm tài khoản/token thật. Set các collection variables cục bộ: baseUrl, email/password, accessToken/refreshToken sau login, ID ví/goal/transaction và version lấy từ GET. `savingsWalletId` phải là ví SAVINGS, khác walletId nguồn khi chuyển. Điền today/month/deadline theo ngày đang test. Version trong JSON là số, không phải chuỗi.

Chạy từng request được chọn; không chạy cả collection như kịch bản tuần tự vì có logout, delete, archive và dữ liệu mẫu cần điều chỉnh. POST tạo mới cần UUIDv4 mới ở idempotencyKey; retry cùng thao tác giữ nguyên key/body; không tái dùng một key cho nhiều operation. Đừng export/chia sẻ collection sau khi đã điền credential/token.

Tái sinh và kiểm collection từ contract, tại `documents/backend/contracts`:

```powershell
npm.cmd run export:postman
npm.cmd run check:postman
npm.cmd run check:demo-runtime
```

check:postman kiểm coverage/path/method/security/requiredparameters/body schema sau thay placeholders; không phải thao tác import/chạy Postman UI. check:demo-runtime kiểm phản hồi đã ghi bởi script smoke, không tự gọi server.

## Voice trong demo

Default `.env.demo`: VOICE_PROVIDER=stub. WAV hợp lệ trả503VOICE_UNAVAILABLE và không ghi tiền. Đây là kiểm đúng trạng thái chưa bật provider. WAV phải PCM16little-endian/mono16000Hz/<=30giây/10MiB; chưa nhậnM4A.

Muốn thử Groq thật: sửa **riêng `.env.demo`** provider=groq/key thật như [T10_GROQ.md](T10_GROQ.md), rồi `docker compose --env-file .env.demo -f compose.demo.yml up -d --wait`. Không tự copy toàn bộ `.env` dev. HealthUP không chứng minh key/model/quota/accuracy. Chuẩn bị WAV có lời nói, thửSwagger; hoặc chủ động chạy smoke với audio thật:

```powershell
python tools/demo_smoke.py --base-url http://127.0.0.1:8082 --voice-mode groq --audio D:\test\recording.wav
```

Lệnh này gọi Groq thật qua backend và tạo thêm cặp tài khoản demo. Không dùng file im lặng để đánh giá nhận diện. Script kiểm200/no-ledger/schema; người dùng vẫn cần xem transcript/amount/date/wallet và đánh giá độ đúng. Phiên T11 chưa chạy lựa chọn này.

## Kết nối React Native/Android khi có thiết bị

| Nơi gọi API | BASE_URL |
|---|---|
| Swagger/Postman trên laptop | http://localhost:8081 cho cách cũ, hoặc8082 cho demoDocker |
| Android Emulator trên cùng laptop | http://10.0.2.2:8081 hoặc8082 tương ứng |
| Điện thoại thật cùng mạngLAN | IP LAN của laptop và cổngapp; không dùng localhost hoặc10.0.2.2 |
| Sau khi deploy công khai | HTTPS URL thực do nhóm chốt; hiện chưa có |

Với demoDocker trên điện thoại LAN, cần chủ động đổi DEMO_BIND_ADDRESS=0.0.0.0 rồi recreateapp, cho phép đúng cổng app trong WindowsFirewall nếu đang chặn; không mở MySQL ra LAN. Phiên này không thay firewall hoặc publishInternet. HTTP Android có thể cần cấu hình networksecurity trong **debugbuild**; release/staging dùngHTTPS. Không có source mobile trong workspace nên chưa chỉnh hoặc kiểm chứng manifest/recorder.

Nhóm ghi kết quả thực tại bảng sau, không đánh dấu dựa trên Swagger/Python:

| Kiểm tra từ app Android | Hiện tại |
|---|---|
| GET health, login/me, securetokenstorage | NOT_RUN — chưa có thiết bị/source |
| Ba ví/tổng1triệu, chi/transfer/allocation và refetchđúng | NOT_RUN |
| 401→singleflightrefresh, logout/revoked→login | NOT_RUN |
| Retry cùngkey, lỗi409/stale/foreign404 | NOT_RUN |
| Ghi âmWAV→draft→sửa/xácnhận, UNKNOWN không ghi | NOT_RUN |

Chốt T11DONE chỉ khi có kết quả Android và URLdemo/môi trường dùng chung theo phạm vi được người dùng xác nhận; hiện giữ IN_PROGRESS. Không tự mở task mới hoặc đưa URL local thành URLstaging.

Nguồn kỹ thuật: [Compose startup/health](https://docs.docker.com/compose/how-tos/startup-order/), [Compose services](https://docs.docker.com/reference/compose-file/services/), [Android emulator10.0.2.2](https://developer.android.com/studio/run/emulator-networking-address), [Android networksecurity](https://developer.android.com/privacy-and-security/security-config).
