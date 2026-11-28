# Hợp đồng API — v1.1.0

Checkpoint T10 bổ sung Groq (28/11/2026): đã thêm adapter **STT → LLM → bản nháp**, chọn `VOICE_PROVIDER=groq` và API key cục bộ để dùng; mặc định vẫn `stub`503. Giữ contract1.1.0/WAV PCM16 mono16kHz/30giây/10MiB. Test HTTP upstream giả đã PASS; **chưa gọi Groq Cloud thật/Android/staging**. Xem [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md) và STATE.md. Các checkpoint stub trước là lịch sử. Không làm T11.

Đặc tả máy đọc tại [contracts/openapi.json](contracts/openapi.json), chuẩn OpenAPI3.0.3; types sinh tại contracts/openapi.generated.ts. **Đã freeze18/11/2026** theo xác nhận người dùng đại diện nhóm. Shape đổi sau freeze phải ghi version/changelog. Đã triển khai30 operation: health,5 auth/profile,6 wallet/category,5 transaction,3 transfer/activity T07 8 saving T08 và2 report T09. T09 đã có overview/monthly; T10 voice có endpoint/adapter/stub503, chưa provider thật. Ngày28/11/2026 bổ sung restore theo yêu cầu người dùng, version1.1.0; mọi operation1.0.0 cũ giữ nguyên, snapshot tại contracts/releases/openapi-1.0.0.json; xem [tiết kiệm](T08_SAVING.md), [ví](T05_WALLETS.md), [thu/chi](T06_TRANSACTIONS.md), [chuyển ví/timeline](T07_TRANSFERS.md).

## Quy ước chung

- Base path /api/v1, JSON UTF-8, field camelCase, enum UPPER_SNAKE_CASE.
- Auth Bearer, trừ register/login/refresh và health giới hạn.
- ID và tiền là string. Không dấu phân tách tiền. Field bắt buộc không được null; nullable chỉ khi được ghi rõ.
- Request không nhận field ngoài hợp đồng; unknown field → 400 INVALID_REQUEST.
- Success trả object trực tiếp, không envelope data/message chung. List: {items,page,size,totalElements,totalPages}. page từ 0, size mặc định 20, tối đa 100; totalElements string.
- Date YYYY-MM-DD; timestamp RFC3339 UTC kết thúc Z.
- Sort giao dịch cố định occurredOn DESC, id DESC. Không cho client truyền tên cột SQL tùy ý.
- version integer >=0 cho optimistic concurrency. DTO không chứa passwordHash, refresh hash hay userId có thể sửa.
- Lỗi: {code,message,fieldErrors:[{field,code,message}],traceId}. Client branch theo code, không theo message tiếng Việt.
- X-Trace-Id trả trên response; log dùng cùng traceId; không chứa secrets/âm thanh. Người dùng đã xác nhận giữ tên header theo code T01 trong phiên T02.

Tiền nhập tối đa 15 chữ số theo BUSINESS_RULES; tiền phản hồi/tổng hợp tối đa 19 chữ số theo DECIMAL(19,0), net có thể âm. Không dùng schema tiền input để chặn tổng hợp hợp lệ. ID là chuỗi số nguyên dương; service phải kiểm tra trần signed BIGINT. OpenAPI mô tả các kiểm tra theo thời gian/trạng thái trong description; schema không thay thế service.

`note` có thể bỏ qua khi tạo theo BUSINESS_RULES hoặc gửi null; response luôn có note (nullable). PATCH giao dịch bắt buộc toàn bộ field form và version, kể cả note (null để xóa); source không được gửi. Đây là làm rõ khác biệt optional/nullable so với DTO tham chiếu viết tay trước T02.

## HTTP status

| HTTP | Code mẫu | Ý nghĩa |
|---|---|---|
| 400 | INVALID_REQUEST, INVALID_DATE_FORMAT | JSON/kiểu/header/query không hợp lệ |
| 401 | INVALID_CREDENTIALS, TOKEN_EXPIRED, SESSION_REVOKED | Chưa xác thực/phiên không hợp lệ |
| 403 | ACCESS_DENIED | Đã xác thực nhưng thiếu quyền chung |
| 404 | RESOURCE_NOT_FOUND | Không tồn tại hoặc không thuộc user |
| 409 | STALE_RESOURCE, INSUFFICIENT_AVAILABLE_BALANCE, IDEMPOTENCY_KEY_REUSED, WALLET_NOT_EMPTY, CONCURRENT_MODIFICATION | Xung đột dữ liệu/trạng thái |
| 422 | INVALID_CATEGORY, CATEGORY_TYPE_MISMATCH, FUTURE_TRANSACTION_DATE | Đúng cấu trúc nhưng sai nghiệp vụ |
| 413/415 | AUDIO_TOO_LARGE / UNSUPPORTED_AUDIO_FORMAT | File không phù hợp |
| 429 | RATE_LIMITED | Quá giới hạn, có Retry-After |
| 502/503/504 | AI_PROVIDER_ERROR / VOICE_UNAVAILABLE / AI_TIMEOUT | Dịch vụ AI lỗi/chưa có/timeout |
| 500 | INTERNAL_ERROR | Lỗi chưa xử lý; không lộ stack trace/SQL |

## Endpoint catalog

Path bên dưới bỏ tiền tố /api/v1. Tất cả ID do backend trả.

| Module | Method + path | Input | Output / lưu ý |
|---|---|---|---|
| auth | POST /auth/register | displayName,email,password | 201 UserResponse |
| auth | POST /auth/login | email,password | 200 TokenResponse |
| auth | POST /auth/refresh | refreshToken | 200 TokenResponse; không Bearer |
| auth | POST /auth/logout | không body | 204; Bearer, revoke session |
| user | GET /me | không | 200 UserResponse + walletSetupRequired |
| category | GET /categories?type=EXPENSE | type optional | 200 {items: Category[]} |
| wallet | POST /wallets | name,kind,openingBalance; Idempotency-Key | 201 WalletResponse, kind=REGULAR/SAVINGS, currency server=VND |
| wallet | GET /wallets?includeClosed=false | boolean mặc định false | 200 {items: WalletResponse[]} |
| wallet | GET /wallets/{id} | id | 200 WalletResponse |
| wallet | PATCH /wallets/{id} | name,version | 200 WalletResponse |
| wallet | POST /wallets/{id}/close | version | 200 WalletResponse; không xóa lịch sử |
| transaction | POST /transactions | TransactionInput; Idempotency-Key | 201 TransactionResponse |
| transaction | GET /transactions | page,size,from,to,walletId,type,categoryCode | 200 TransactionPage |
| transaction | GET /transactions/{id} | id | 200 TransactionResponse |
| transaction | PATCH /transactions/{id} | TransactionUpdateInput (không source) + version | 200 TransactionResponse; tất cả field form phải có, note nullable |
| transaction | DELETE /transactions/{id}?version=0 | version bắt buộc | 204; lần sau 404 |
| saving | POST /goals | walletId,name,targetAmount,deadline; Idempotency-Key | 201 GoalResponse; wallet phải là SAVINGS |
| saving | GET /goals?includeArchived=false | boolean | 200 {items: GoalResponse[]} |
| saving | GET /goals/{id} | id | 200 GoalResponse, có walletId/walletName/availableInWallet |
| saving | PATCH /goals/{id} | name,targetAmount,deadline,version | 200 GoalResponse |
| saving | POST /goals/{id}/archive | version | 200 GoalResponse; net allocation=0 |
| saving | POST /goals/{id}/restore | version | 200 GoalResponse; active owned SAVINGS wallet; clears archivedAt, preserves history and money |
| saving | POST /goals/{id}/entries | type,amount,note; Idempotency-Key | 201 GoalEntryResponse; ví suy ra từ goal |
| saving | GET /goals/{id}/entries | page,size | 200 GoalEntryPage; createdAt DESC,id DESC |
| transfer | POST /transfers | sourceWalletId,destinationWalletId,amount,occurredOn,note; Idempotency-Key | 201 TransferResponse |
| transfer | GET /transfers | page,size,from,to,walletId | 200 TransferPage |
| report | GET /activities | page,size,from,to,walletId,kind | 200 ActivityPage; kind optional INCOME/EXPENSE/TRANSFER |
| report | GET /overview?month=2026-11 | month bắt buộc | 200 overview toàn bộ ví |
| report | GET /reports/monthly?month=2026-11&walletId=1 | month bắt buộc, walletId optional | 200 monthly report |
| voice | POST /voice/parse | multipart audio + walletId optional | 200 VoiceDraft; không ghi tiền |

Filters từ/to inclusive, nếu có cả hai thì from ≤ to. Không truyền thì không giới hạn ngày; giới hạn bởi pagination. walletId filter phải thuộc user, nếu không 404. List rỗng trả 200 items=[], không 404.

Transfer chỉ create/list (append-only), list sort occurredOn DESC,id DESC; sửa sai bằng transfer ngược vẫn phải đủ khả dụng. Quy tắc này đã xác nhận khi freeze v1 ngày 18/11/2026.
List ví/goals không phân trang trong MVP. Giới hạn 50 ví và 100 goals active/người vẫn là đề xuất cần xác nhận trước khi áp; T05 không áp giới hạn số ví. Trùng tên ví (kể cả tên ví đóng) trả409 CONCURRENT_MODIFICATION với thông báo chọn tên khác, không bổ sung mã lỗi sau freeze.

GET /activities là read model tổng hợp, không phải bảng mới: mỗi transaction chưa xóa tạo một item INCOME/EXPENSE; mỗi transfer tạo đúng một item TRANSFER. walletId match một trong hai đầu transfer. Sort occurredOn DESC, createdAt DESC, kind ASC, recordId DESC để ổn định giữa hai bảng. Không đưa allocation vào activity thu/chi. Khi mở transaction dùng /transactions/{id}; transfer chỉ đọc từ item lịch sử trong MVP, không có sửa/xóa.

## Payload giao dịch

~~~json
{
  "walletId": "1",
  "type": "EXPENSE",
  "amount": "50000",
  "categoryCode": "FOOD",
  "occurredOn": "2026-11-15",
  "note": "Ăn trưa",
  "source": "MANUAL"
}
~~~

TransactionResponse thêm id, categoryLabel, walletName, version, createdAt, updatedAt; không thêm trường user nhạy cảm. Với PATCH, source là nguồn ban đầu, không cho đổi; body update bỏ source. note null dùng để xóa ghi chú.

## Báo cáo và tổng quan

overview: totals {balance,allocated,available,currency}; wallets[]; monthSummary {month,income,expense,net}; recentTransactions tối đa5 thu/chi chưa xóa trên toàn bộ lịch sử, không lọc theo month (người dùng xác nhận28/11/2026); sort occurredOn DESC,id DESC. Overview gồm tất cả ví owned kể cả ví đóng, cùng snapshot.
monthly: month, walletId nullable (null nghĩa tất cả ví), income,expense,net,expenseByCategory[] {categoryCode,label,amount,percentage}.
Breakdown sort amount DESC,categoryCode ASC; percentage là number0..100, HALF_UP2; tổng có thể lệch 0.01 do rounding. Khi expense=0, breakdown rỗng.
Không đưa openingBalance, transfer, goal entries vào income/expense. Số dư overview là hiện tại, không phải số dư cuối month được chọn.

T08 dùng mã v1 sẵn có: REGULAR/deadline range sai400 INVALID_REQUEST; malformed date400 INVALID_DATE_FORMAT; release vượt net riêng goal409 INSUFFICIENT_AVAILABLE_BALANCE; archive còn tiền/goal đã archive/ví đóng409 CONCURRENT_MODIFICATION. Restore dùng version, ví phải active; giữ ID/deadline/lịch sử/tiền, archivedAt=null, goal quá hạn vẫn OVERDUE, active/current-version no-op200. Version bảo vệ metadata; entries không đổi version. Archive net0 được phép khi ví đã đóng, giữ lịch sử. Xem T08_SAVING.md.

## Goal response

GoalResponse: id,walletId,walletName,name,targetAmount,currentAmount,remainingAmount,availableInWallet,deadline,status,progressPercent,archivedAt,version,createdAt,updatedAt. remainingAmount=max(target-current,0). progressPercent làm tròn 2 chữ số và có thể >100. archivedAt là trạng thái lưu trữ riêng, không thêm ARCHIVED vào enum status tính từ tiền/ngày.
GoalEntryResponse: id,goalId,walletId (server suy ra),type,amount,note,createdAt. Create entry không nhận walletId; không update/delete entry.

## AI contract stub

VoiceDraft: draftId UUID; status READY/NEEDS_INPUT/UNSUPPORTED; actionType INCOME/EXPENSE/TRANSFER/UNKNOWN; transcript; transaction nullable; transfer nullable; missingFields; warnings.
INCOME/EXPENSE: transaction chứa walletId,amount,categoryCode,occurredOn,note; transfer=null.
TRANSFER: transfer chứa sourceWalletId,destinationWalletId,amount,occurredOn,note; transaction=null.
UNKNOWN: cả transaction/transfer=null, status=NEEDS_INPUT hoặc UNSUPPORTED; không được READY. Mobile giữ transcript để người dùng chọn hoạt động và điền form.
Các field bản nháp nullable khi chưa biết. Với nhiều ví không tự chọn ví theo vị trí: walletId hint từ request chỉ áp dụng thu/chi; transfer phải xác định cả hai ví từ câu hoặc yêu cầu bổ sung. Chỉ nhận diện tên ví thuộc user, mơ hồ thì missingFields tương ứng.
Ngày tham chiếu lấy server tại lúc nhận request theo timezone dự án; không nhận thời gian tùy ý từ client.
READY vẫn cần người dùng xác nhận: INCOME/EXPENSE → POST /transactions (source=VOICE); TRANSFER → POST /transfers. Thiếu dữ kiện không bịa. Không có endpoint lưu UNKNOWN hoặc bảng draft trong MVP; bản nháp chỉ nằm bộ nhớ client, có thể mất khi đóng app. API chưa tích hợp thật trả 503 VOICE_UNAVAILABLE, không giả vờ AI thành công.
Người dùng xác nhận28/11/2026: WAV RIFF PCM16little-endian mono16kHz,<=30giây,<=10MiB/file/11MiBrequest; MIME audio/wav,audio/x-wav,audio/wave, kiểm nội dung/duration. Default503 VOICE_UNAVAILABLE, không fakeREADY. Hint closed400 INVALID_REQUEST theo statuses frozen (voice không có409); default timeout10s/max2concurrent một JVM. Xem T10_VOICE.md.
