# Test API hiện có bằng Swagger UI

Checkpoint T10 bổ sung Groq (28/11/2026): đã thêm adapter **STT → LLM → bản nháp**, chọn `VOICE_PROVIDER=groq` và API key cục bộ để dùng; mặc định vẫn `stub`503. Giữ contract1.1.0/WAV PCM16 mono16kHz/30giây/10MiB. Test HTTP upstream giả đã PASS; **chưa gọi Groq Cloud thật/Android/staging**. Xem [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md) và STATE.md. Các checkpoint stub trước là lịch sử. Không làm T11.

Checkpoint hiện hành T10 (28/11/2026): **adapter + stub503 đã hoàn thành backend local; chưa tích hợp STT/NLP/LLM thật**. Người dùng chọn WAV PCM16 mono16kHz/30giây/10MiB. Contract1.1.0 giữ shape;30operation trước T10 và1voice stub. Verify199tests PASS. Xem [T10_VOICE.md](T10_VOICE.md), [T10_VERIFICATION.md](T10_VERIFICATION.md), STATE.md. Các checkpoint trước là lịch sử; dừng sau T10, không làm T11.

Checkpoint hiện hành T09 (28/11/2026): overview và báo cáo tháng/category đã triển khai backend local, contract1.1.0 giữ shape;30operation implemented/1voice planned. Verify176tests PASS. Xem [T09_REPORTS.md](T09_REPORTS.md), [T09_VERIFICATION.md](T09_VERIFICATION.md) và STATE.md. Các checkpoint cũ bên dưới là lịch sử; chưa Android/staging/dev flow. Dừng sau T09.

Lịch sử T08 restore (trước T09): contract1.1.0 bổ sung khôi phục goal theo yêu cầu28/11/2026; xem [T08_RESTORE.md](T08_RESTORE.md). Trạng thái hiện hành là checkpoint T09 ở đầu tài liệu.

T08 (27/11/2026): goal/entries đã triển khai backend local, tổng27 operation; overview/monthly T09 và voice T10 chưa triển khai. Xem [T08_SAVING.md](T08_SAVING.md), [T08_VERIFICATION.md](T08_VERIFICATION.md) và STATE.md. Giữ frozen v1.0.0, V1–V4 và dữ liệu dev; chưa Android/staging. Dừng sau T08. Walkthrough đầy đủ7 API tiết kiệm, body/key/version/số dư ở [hướng dẫn T08](T08_SAVING.md). Các mục bên dưới hướng dẫn API T04–T07 và lịch sử sửa lỗi startup.

Swagger UI dùng springdoc 2.5.0, tải contract v1.1.0 tại `/openapi.json` (bổ sung restoreGoal ngày28/11/2026). File được Maven đóng gói từ documents/backend/contracts/openapi.json, không duy trì bản sao sửa tay hoặc dùng spec suy ra từ controller chưa đầy đủ. Build từ project có đủ backend_app và documents/backend/contracts.

## 1. Khởi động

Mở Docker Desktop, rồi tại PowerShell:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1
```

Nếu máy mới chưa có key JWT, chạy initialize-auth-secret.ps1 trước theo T04_AUTH.md. Lần khởi động có thể áp các migration T03 còn thiếu vào DB dev; không cần xóa volume.

Nếu gặp `Port 8080 was already in use`, app khác hoặc một lần chạy backend trước đang dùng cổng. MySQL/Flyway có thể đã thành công nhưng Spring vẫn dừng trước khi phục vụ HTTP. Dừng backend cũ bằng Ctrl+C ở terminal đang chạy (hoặc nút Stop của IDE), rồi chạy lại. Nếu muốn giữ tiến trình đó, dùng cổng khác:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

Với lệnh này, dùng **http://localhost:8081/swagger-ui/index.html** và health **http://localhost:8081/actuator/health**; thay8080 bằng8081 ở mọi URL bên dưới. Không mở nhầm8080 vì có thể đang xem app cũ. `-Port` chỉ đổi HTTP backend, MySQL vẫn3307. Script mới báo cổng bận trước khi chạy Docker/Maven và không dừng tiến trình nào. Mặc định8080; khi không truyền -Port, có thể dùng SERVER_PORT từ .env/process. Không sửa mật khẩu hoặc xóa volume để xử lý lỗi cổng.

Để xem PID đang nghe8080 mà không dừng nó:

```powershell
Get-NetTCPConnection -LocalPort 8080 -State Listen |
    Select-Object LocalAddress, LocalPort, OwningProcess
```

Chờ log ứng dụng Started, mở **http://localhost:8080/swagger-ui/index.html**. Có thể dùng http://localhost:8080/swagger-ui.html để chuyển tới UI. Không cần đăng nhập để xem trang/spec.

Hiện test được health/auth/user/wallet/category/transaction/transfer/saving và GET activities trong nhóm report (**30 operation**). Hướng dẫn [ví T05](T05_WALLETS.md), [thu chi T06](T06_TRANSACTIONS.md), [transfer/timeline T07](T07_TRANSFERS.md), [goal/entries T08](T08_SAVING.md). Overview/monthly đã triển khai tại T09; voice có endpoint/stub503 tại T10; chưa tích hợp provider thật. Không coi việc có trong Swagger là endpoint đã có code.

## 2. Health

Mở GET /actuator/health → Try it out → Execute. Mong đợi 200 và `{"status":"UP"}`.

## 3. Đăng ký

Mở POST /api/v1/auth/register → Try it out, thay Request body bằng dữ liệu demo:

```json
{
  "displayName": "Swagger Demo",
  "email": "swagger-demo@example.com",
  "password": "SwaggerDemo123!"
}
```

Execute → mong đợi **201**, body có id string, displayName, email và walletSetupRequired=true nếu user mới chưa có ví. Register không cấp token. Nếu email đã được dùng, trả409 EMAIL_ALREADY_EXISTS; dùng email khác hoặc login với tài khoản bạn đã tạo.

Đây là tài khoản ứng dụng, không dùng tài khoản root MySQL hoặc đăng nhập Docker Desktop.

## 4. Đăng nhập và Authorize

POST /api/v1/auth/login → Try it out → điền email/password cùng tài khoản trên → Execute. Mong đợi **200** với accessToken, refreshToken, tokenType, expiresIn, sessionExpiresAt.

Nếu đã có tài khoản, bỏ qua đăng ký. Đăng nhập bằng tài khoản ứng dụng của bạn; không dùng root MySQL hoặc tài khoản Docker Desktop. Giữ refreshToken mới nhất để refresh khi access token hết hạn; không chia sẻ giá trị thật trong log/ảnh.

Copy **giá trị accessToken** → nút **Authorize** ở đầu trang → dán vào ô bearerAuth → Authorize → Close. Chỉ dán token, **không thêm chữ Bearer**, vì UI tự thêm prefix theo HTTP bearer scheme. Không dán refreshToken vào ô này. Không chia sẻ ảnh response có token.

## 5. Xem user hiện tại

GET /api/v1/me → Try it out → Execute → mong đợi **200**, đúng user bạn đã đăng nhập. Chưa Authorize hoặc token lỗi trả401. Không có ô userId để chọn user khác; owner lấy từ token/session.

Tài khoản mới chưa có ví: walletSetupRequired=true; đã có ít nhất một ví: false. Test các nhóm wallet/category/transaction ở mục8 bên dưới trước khi logout. Nếu thao tác quá15phút, refresh theo mục6 và Authorize lại, không cần xóa dữ liệu để tiếp tục.

## 6. Refresh

POST /api/v1/auth/refresh → Try it out → điền refreshToken lấy từ response login:

```json
{
  "refreshToken": "DAN_REFRESH_TOKEN_HIEN_TAI_CUA_BAN"
}
```

Execute → mong đợi **200**, nhận bộ token mới. Lưu refreshToken mới để dùng lần sau. Mở Authorize và thay accessToken bằng giá trị mới (có thể bấm Logout trong hộp Authorize để xóa giá trị cũ trước).

Không bấm Execute lần nữa với refreshToken cũ: token chỉ dùng một lần. Dùng lại trả401 REFRESH_REUSE_DETECTED và thu hồi cả phiên; access/refresh mới của phiên đó cũng không dùng được. Khi đó login lại.

## 7. Logout thực sự

POST /api/v1/auth/logout → Try it out → Execute với accessToken đã Authorize; không có body. Mong đợi **204**, không response body. Gọi GET /me tiếp với token đó → **401 SESSION_REVOKED**.

Nút **Logout trong hộp Authorize của Swagger chỉ xóa token ở UI**, không gọi API thu hồi phiên. Muốn thu hồi trên server phải Execute POST /api/v1/auth/logout.

Swagger không lưu Authorize qua reload (persistAuthorization=false). Sau reload cần dán lại accessToken còn hiệu lực.

## 8. Luồng đầy đủ ví → thu/chi → sửa/xóa

Mỗi request đều Try it out → điền body/path/query/header → Execute. Đọc **Server response → Code** và **Response body** (phần Example Value/Responses chỉ là tài liệu mẫu). Nếu dùng -Port8081, cả trang và Request URL phải là8081.

Lưu các giá trị thật từ response: **W** là id ví, **T** là id giao dịch, và version riêng cho từng resource. Các ví dụ dùng walletId="1"; **thay bằng W thực tế**, không mặc định mọi id đều là1. Tiền/ID là string, version là JSON number. Các số dư bên dưới giả sử tạo ví mới và chỉ thực hiện đúng các thao tác này.

### 8.1. Danh mục — GET /api/v1/categories

Trong nhóm category, không gửi type:200 và11 danh mục seed active. type=EXPENSE:7; type=INCOME:4. Mỗi item có code/type/label; FOOD dùng cho EXPENSE, SALARY dùng cho INCOME. Không gửi nhãn tiếng Việt thay categoryCode.

### 8.2. Tạo ví — POST /api/v1/wallets

Sinh UUID mới trong PowerShell rồi dán vào ô **Idempotency-Key**:

```powershell
[guid]::NewGuid().ToString()
```

Body (chọn tên chưa dùng trong tài khoản):

```json
{
  "name": "Ví Swagger 27-11",
  "kind": "REGULAR",
  "openingBalance": "300000"
}
```

Mong đợi201, lưu W=id, version=0. balance=available="300000", allocated="0", closedAt=null. GET /me chuyển walletSetupRequired=false. Trùng tên409: đổi tên và dùng key mới cho thao tác tạo mới.

Gửi lại đúng key/body:201, cùng id, không thêm ví. Đổi body nhưng giữ key cũ:409 IDEMPOTENCY_KEY_REUSED. Retry trả snapshot gốc kể cả ví đã đổi tên sau đó; GET detail mới phản ánh trạng thái hiện tại.

### 8.3. Danh sách/chi tiết/đổi tên ví

- GET `/api/v1/wallets`, includeClosed=false:200, items chứa W; tài khoản có ví cũ sẽ có thêm các item khác.
- GET `/api/v1/wallets/{id}`, nhập W:200 và đúng số dư. ID không tồn tại hoặc của tài khoản khác404.
- PATCH `/api/v1/wallets/{id}`, nhập W, body dưới nếu version hiện tại là0:

```json
{ "name": "Ví Swagger đã đổi tên", "version": 0 }
```

Mong đợi200, version=1, số dư vẫn300000. Gửi lại version0:409 STALE_RESOURCE. Luôn GET lại khi không chắc version. Không gửi openingBalance/kind/balance/userId trong PATCH.

### 8.4. Đóng ví — POST /api/v1/wallets/{id}/close

Với W còn300000, gửi **version ví hiện tại**, ví dụ sau bước rename:

```json
{ "version": 1 }
```

Mong đợi409 WALLET_NOT_EMPTY, closedAt vẫnnull. Nếu dùng version cũ, nhận STALE_RESOURCE trước khi kiểm tra số dư.

Để test200, tạo ví thứ hai tên "Ví Swagger rỗng" với openingBalance="0" và **key mới**. Dùng id ví rỗng, close với version0:200, closedAt có UTC timestamp, version tăng. GET wallets mặc định bỏ ví đóng; includeClosed=true hiện lại; GET detail vẫn200. Không nhầm id ví rỗng với W vì các bước thu/chi sau dùng ví W còn active.

### 8.5. Tạo khoản chi — POST /api/v1/transactions

Trong nhóm transaction, dùng Idempotency-Key **mới** (khác key tạo ví). Body:

```json
{
  "walletId": "1",
  "type": "EXPENSE",
  "amount": "50000",
  "categoryCode": "FOOD",
  "occurredOn": "2026-11-26",
  "note": "Ăn trưa",
  "source": "MANUAL"
}
```

Thay walletId bằng W. Ngày ví dụ là ngày quá khứ; có thể dùng hôm nay tại Việt Nam, không dùng ngày mai. Mong đợi201, lưu T=id/version=0, có walletName/categoryLabel. GET wallet W: balance=available="250000", allocated="0".

Giữ key và body gốc, Execute lại:201 cùng T, số dư vẫn250000. Đổi amount nhưng giữ key:409 IDEMPOTENCY_KEY_REUSED. Khôi phục body gốc hoặc sinh key mới cho lệnh mới.

### 8.6. Danh sách/chi tiết thu chi

GET `/api/v1/transactions`:200, items và page/size/totalElements/totalPages; totalElements là string. Thử walletId=W, type=EXPENSE, categoryCode=FOOD, from=2026-11-01, to=2026-11-30, page=0, size=20. From/to inclusive, sort occurredOn DESC,id DESC; không có filter sort tùy ý. Nếu ví mới chỉ có một khoản chi thì tổng theo wallet filter là"1". Không kết quả trả items=[]; page bắt đầu0, size tối đa100.

GET `/api/v1/transactions/{id}` với T:200, amount="50000", version=0. Không nhập W vào ô transaction id chỉ vì hai giá trị trông giống nhau.

### 8.7. Sửa khoản chi — PATCH /api/v1/transactions/{id}

Nhập T, body đủ form, thay walletId bằng W:

```json
{
  "walletId": "1",
  "type": "EXPENSE",
  "amount": "80000",
  "categoryCode": "FOOD",
  "occurredOn": "2026-11-26",
  "note": null,
  "version": 0
}
```

Mong đợi200, version=1, note=null; source vẫnMANUAL, không gửi source trong PATCH. GET wallet W: balance=available="220000". Gửi version0 lần nữa:409 STALE_RESOURCE và dữ liệu không đổi. Bỏ key note hoặc thêm source:400. Note bắt buộc hiện diện khi PATCH, nhưng được null.

### 8.8. Xóa khoản chi — DELETE /api/v1/transactions/{id}

Nhập T và query version hiện tại (ví dụ1), **không body**. Mong đợi204, Response body trống; GET wallet W trở lại300000. GET T hoặc DELETE T lần hai:404; list không có T. Đây là xóa mềm, không mất row lịch sử trong DB.

Nếu gửi lại POST8.5 với key/body ban đầu sau khi đã xóa T, vẫn nhận201/snapshot T ban đầu và không tạo lại khoản chi; GET T vẫn404, số dư vẫn300000.

### 8.9. Tạo khoản thu và kiểm tra bất biến

Để test INCOME, dùng key mới, type=INCOME, amount="100000", categoryCode=SALARY, các field khác như create ở trên. Với W đang300000, mong đợi201 và balance400000.

Muốn thấy lỗi xóa khoản thu đã được dùng: tạo ví thử khác openingBalance="0", tạo INCOME100000/SALARY rồi EXPENSE80000/FOOD. Ví còn20000. DELETE khoản thu bằng version hiện tại:409 INSUFFICIENT_AVAILABLE_BALANCE, không xóa. PATCH khoản thu xuống50000 (đủ form/note/version):409. Xóa khoản chi trước rồi có thể xóa khoản thu. Đây là kiểm tra ràng buộc tiền, không phải lỗi cần sửa bằng cách bỏ validation.

Kiểm tra đổi ví và quyền account khác theo [T06_TRANSACTIONS.md](T06_TRANSACTIONS.md). Thử thêm transfer/timeline ở mục9 trước khi logout; refresh theo mục6 nếu token hết hạn, rồi logout thực sự theo mục7. Có27 operation hiện hành; overview/monthly/voice vẫn chưa triển khai.

## 9. T07 — transfer và activity timeline

Khởi động lại source mới bằng helper (ví dụ -Port8081, dùng cú pháp `-Port 8081`) và mở đúng Swagger port, login/Authorize. Chuẩn bị hai ví active cùng account: nguồn500000, đích300000, không allocated để dễ đối chiếu. Có thể dùng ví đang có nhưng phải tính theo số dư thực tế; không reset volume. Tạo key UUID mới cho lệnh transfer, khác key tạo ví/thu chi.

POST `/api/v1/transfers`, thay source/destination bằng ID thực tế:

```json
{
  "sourceWalletId": "2",
  "destinationWalletId": "1",
  "amount": "100000",
  "occurredOn": "2026-11-27",
  "note": "Chuyển thử T07"
}
```

Mong đợi201; GET ví nguồn400000, ví đích400000, tổng hai ví vẫn800000. Có thêm ví cash200000 thì tổng ba ví vẫn1000000. Không tạo thêm transaction thu/chi. Execute lại cùng key/body:201 cùng transfer id, không ghi lại. Đổi body giữ key409 IDEMPOTENCY_KEY_REUSED.

GET `/api/v1/transfers`:200 wrapper items/page/size/totalElements/totalPages. Thử walletId=nguồn hoặc đích đều có transfer đó đúng một lần; from/to inclusive, mặc định page0/size20<=100. Sort occurredOn DESC,id DESC. List chỉ có dữ liệu account hiện tại, ví đóng vẫn đọc lịch sử.

GET `/api/v1/activities` trong nhóm **report**:200, mỗi item có kind và record. Transfer có kind=TRANSFER/record=TransferResponse, chỉ một item kể cả khi filter nguồn/đích. Thu/chi T06 có kind=INCOME/EXPENSE và record.type tương ứng; deleted transactions và goal entries không có trong timeline. Thử kind=TRANSFER,INCOME,EXPENSE và walletId/from/to/page/size. Sort timeline là occurredOn DESC,createdAt DESC,kind ASC,recordId DESC; ID hai bảng có thể trùng nên phân biệt bằng kind+record.id.

Thử chuyển quá available nguồn:409 INSUFFICIENT_AVAILABLE_BALANCE; cùng source/destination400; foreign/missing wallet404; ví đóng409 CONCURRENT_MODIFICATION; ngày mai422. Request lỗi không ghi. Không có transfer GET detail/PATCH/DELETE; điều chỉnh bằng POST transfer ngược với **key mới**, nguồn/đích đổi chỗ và vẫn phải đủ available. Hướng dẫn/balance mẫu đầy đủ ở [T07_TRANSFERS.md](T07_TRANSFERS.md).

## Khi có lỗi

| Kết quả | Kiểm tra |
|---|---|
| Không mở được UI | App đã khởi động ở8080 chưa? Sau khi thêm dependency cần dừng process cũ rồi chạy lại |
| Failed to load API definition | Mở http://localhost:8080/openapi.json; build từ checkout có documents/backend/contracts/openapi.json |
| 400 INVALID_REQUEST | Body đúng field/kiểu, không field thừa; password >=8 ký tự và <=72 UTF8 bytes |
| 401 INVALID_CREDENTIALS | Email/password tài khoản ứng dụng phải đúng, password không được tự trim |
| 401 INVALID_TOKEN/TOKEN_EXPIRED | Authorize bằng accessToken, không thêm Bearer; refresh hoặc login lại khi cần |
| 401 SESSION_REVOKED/REFRESH_REUSE_DETECTED | Login lại; token cũ của phiên đã thu hồi không dùng tiếp |
| 429 RATE_LIMITED | Đợi số giây trong Retry-After; không Execute liên tục |
| Port 8080 was already in use | Dừng app cũ bằng Ctrl+C/IDE Stop hoặc start-local.ps1 -Port 8081 rồi mở đúng URL8081 |
| 503 VOICE_UNAVAILABLE ở POST voice | T10 hiện chỉ có adapter/stub, chưa provider thật; dùng nhập tay, xem T10_VOICE.md |
| 403 ở wallet/category/transaction hoặc POST/GET transfers/GET activities | Có thể gọi app cũ ở8080; khởi động source mới và mở đúng port, Authorize lại |
| 403 ở transfer detail/PATCH/DELETE | Các route này không có trong contract; transfer chỉ create/list, không phải thiếu quyền cần mở thêm |
| 404 RESOURCE_NOT_FOUND | ID không tồn tại, đã xóa hoặc thuộc account khác; phân biệt wallet id và transaction id |
| 409 STALE_RESOURCE | GET lại resource và dùng version mới nhất |
| 409 IDEMPOTENCY_KEY_REUSED | Key đã gắn thao tác/body khác; retry đúng body gốc hoặc key mới cho thao tác mới |
| 409 WALLET_NOT_EMPTY/INSUFFICIENT_AVAILABLE_BALANCE | Kiểm tra số dư/phân bổ và điều kiện nghiệp vụ; request lỗi không ghi dữ liệu |
| 422 CATEGORY_TYPE_MISMATCH/INVALID_CATEGORY | Chọn categoryCode active đúng INCOME/EXPENSE |
| 422 FUTURE_TRANSACTION_DATE | occurredOn không vượt hôm nay tại Asia/Ho_Chi_Minh |

Kiểm tra backend hiện hành T08: `mvnw.cmd verify` PASS153 tests,0 lỗi/skip; runtime286 saving+253 transfer/activity+239 transaction+128 wallet+113 auth PASS, frozen spec/types/packaged JAR khớp. Xem [T08_VERIFICATION.md](T08_VERIFICATION.md). Chưa click browser/Android/staging hoặc tự chạy fixture T08 trên volume dev.

Sửa script27/11/2026:5 kiểm tra PASS với socket TCP thật và Docker/Maven stub trong fixture riêng ở target/port-startup-smoke.ps1: cổng bận bị chặn trước Docker, DatabaseOnly không bị ảnh hưởng, -Port ghi đè SERVER_PORT, SERVER_PORT được dùng khi không truyền -Port, cổng0 bị từ chối. Chưa chạy lại app thật/97 tests hoặc click browser trong lượt sửa script; không đổi Java/API/contract/migration/DBdev. Kiểm tra cổng là preflight, không giữ chỗ cổng nếu tiến trình khác chiếm sau đó.

T09: GET /api/v1/overview?month=2026-11 và GET /api/v1/reports/monthly?month=2026-11; walletId optional chỉ monthly. Không Idempotency-Key. Cách so kết quả/fixture/lỗi tại T09_REPORTS.md; recent5toàn lịch sử, totals hiện tại.

T10: [upload WAV bằng Swagger và mong đợi503 đúng](T10_VOICE.md). Body multipart audio file +walletId hintoptional; WAV PCM16mono16kHz<=30giây. Không gửiJSON/transcript/userId/query. Thửvalidfixture target/t10-silence.wav sauverify.
