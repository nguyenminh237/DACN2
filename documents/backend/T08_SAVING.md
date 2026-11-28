# T08 — Mục tiêu và phân bổ trong ví tiết kiệm

Backend thực tế: `backend_app/`. T08 triển khai 8 operation theo contract1.1.0 (thêm restore theo yêu cầu28/11/2026). Tiền/ID là chuỗi; owner lấy từ JWT. Không gọi ngân hàng, không tự chia tiền và không tự chi khi đạt mục tiêu. Xem [bằng chứng kiểm tra](T08_VERIFICATION.md).

## Các API

| Method/path sau /api/v1 | Input | Kết quả |
|---|---|---|
| POST /goals | Idempotency-Key; walletId,name,targetAmount,deadline | 201 GoalResponse, currentAmount ban đầu 0 |
| GET /goals | includeArchived=false mặc định | 200 {items}, không phân trang |
| GET /goals/{id} | ID mục tiêu | 200 số liệu hiện tại |
| PATCH /goals/{id} | name,targetAmount,deadline,version đầy đủ | 200; walletId bất biến |
| POST /goals/{id}/archive | version | 200 khi currentAmount=0 |
| POST /goals/{id}/restore | version | 200 khôi phục, ví SAVINGS còn hoạt động |
| POST /goals/{id}/entries | Idempotency-Key; type,amount,note tùy chọn/null | 201 entry ALLOCATE hoặc RELEASE |
| GET /goals/{id}/entries | page=0,size=20 mặc định, size<=100 | 200 page; createdAt DESC,id DESC |

Không có sửa/xóa entry hoặc xóa goal. Có restore goal archive theo [T08_RESTORE.md](T08_RESTORE.md). Điều chỉnh phân bổ bằng entry ngược, dùng key mới. GET list không quy định thứ tự trong contract; implementation dùng deadline ASC,id ASC cho ổn định. Không áp giới hạn 100 goals active vì chưa xác nhận.

## Tự kiểm tra bằng Swagger

Mở Docker Desktop, chờ engine sẵn sàng. Từ PowerShell:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

Nếu app cũ đang chạy, Ctrl+C trong đúng terminal rồi khởi động lại để nạp code/spec mới. Nếu cổng 8081 bận, chọn cổng khác và dùng URL tương ứng. Không xóa volume MySQL.

Mở http://localhost:8081/actuator/health — mong đợi HTTP200 `{"status":"UP"}`. Mở http://localhost:8081/swagger-ui/index.html; login, copy accessToken và dán vào Authorize/bearerAuth (chỉ token, không thêm `Bearer`). Token hết hạn thì refresh/login, Authorize lại. Xem [hướng dẫn auth/Swagger](SWAGGER_TEST.md).

### 1. Tạo ví SAVINGS thử nghiệm

Dùng tên mới, không sửa ví BIDV đang dùng của bạn. POST `/api/v1/wallets`, Idempotency-Key mới (PowerShell `[guid]::NewGuid().ToString()`):

```json
{
  "name": "Tiết kiệm thử T08",
  "kind": "SAVINGS",
  "openingBalance": "1000000"
}
```

Lưu `id` thực tế làm walletId. Ví REGULAR không tạo goal được; không thể đổi kind của ví đã có. Với ví SAVINGS có sẵn, có thể nạp thêm bằng transfer T07.

### 2. Tạo hai mục tiêu

POST `/api/v1/goals`, mỗi lần **key mới**. Thay `4` bằng walletId vừa nhận, chọn deadline từ hôm nay theo giờ Việt Nam đến 2100-12-31. Ví dụ sau dùng 2027-12-31; nếu chạy sau ngày đó hãy đổi deadline:

```json
{
  "walletId": "4",
  "name": "Khoản khẩn cấp",
  "targetAmount": "500000",
  "deadline": "2027-12-31"
}
```

Lần hai dùng name=`Mua laptop`, targetAmount=`"20000000"`, cùng walletId. Lưu hai goal id thực tế. Mong đợi201, currentAmount=`"0"`, progressPercent=0, version=0. Tổng target lớn hơn tiền ví vẫn hợp lệ; tạo goal chưa phân bổ tiền.

### 3. Phân bổ vào từng mục tiêu

POST `/api/v1/goals/{id}/entries`, id mục tiêu khẩn cấp và key mới:

```json
{
  "type": "ALLOCATE",
  "amount": "200000",
  "note": "Dành cho tình huống khẩn cấp"
}
```

Với laptop, gửi ALLOCATE amount=`"400000"`, key mới; note có thể bỏ hoặc null. Không gửi walletId, goalId, userId hoặc ngày trong body entry; server suy ví từ goal và ghi createdAt UTC.

GET `/api/v1/goals`, GET `/api/v1/goals/{id}` và GET `/api/v1/wallets/{walletId}`:

| Số liệu | Mong đợi |
|---|---|
| Khẩn cấp | currentAmount="200000", targetAmount="500000", progressPercent=40 |
| Laptop | currentAmount="400000", targetAmount="20000000", progressPercent=2 |
| Cả hai goal | availableInWallet="400000" |
| Ví | balance="1000000", allocated="600000", available="400000" |

GET `/api/v1/activities` và `/api/v1/transactions`: các entry vừa tạo không xuất hiện. Nếu tài khoản có lịch sử khác thì lịch sử đó vẫn còn; thao tác T08 không thêm thu/chi/transfer.

Thử gửi lại đúng key/body ALLOCATE200000: nhận201 với **entry cũ**, không cộng thêm tiền. Cùng key đổi amount:409 IDEMPOTENCY_KEY_REUSED. Khi muốn thêm một lần phân bổ thật, phải dùng key mới.

### 4. Kiểm tra đủ tiền và RELEASE

Ở trạng thái trên, laptop ALLOCATE400001 bằng key mới →409 INSUFFICIENT_AVAILABLE_BALANCE; allocated/available giữ nguyên. RELEASE200001 từ goal khẩn cấp cũng409: không được lấy tiền đang dành cho laptop.

POST entries của khẩn cấp với key mới:

```json
{
  "type": "RELEASE",
  "amount": "100000",
  "note": null
}
```

Mong đợi201; khẩn cấp currentAmount="100000", progressPercent=20; ví balance="1000000", allocated="500000", available="500000". RELEASE chỉ bỏ dành riêng, không rút tiền ra khỏi ví.

GET `/api/v1/goals/{id}/entries?page=0&size=1` trả entry mới nhất, totalElements="2", totalPages=2 cho goal khẩn cấp ở bước này. Page1 là entry cũ. Entry append-only nên không có PATCH/DELETE.

### 5. Sửa đích và xem trạng thái động

GET goal laptop lấy version mới nhất, rồi PATCH `/api/v1/goals/{id}`:

```json
{
  "name": "Laptop cá nhân",
  "targetAmount": "300000",
  "deadline": "2027-12-31",
  "version": 0
}
```

Thay version bằng giá trị vừa đọc. Mong đợi200: currentAmount vẫn="400000", remainingAmount="0", status=COMPLETED, progressPercent=133.33. Đổi đích không tạo thêm tiền và không tự chi tiền. Gửi lại version cũ sau thay đổi →409 STALE_RESOURCE; GET lại trước khi sửa tiếp.

COMPLETED được ưu tiên khi current>=target. Chưa đủ tiền và deadline đã qua →OVERDUE; còn lại ACTIVE. Rút bớt sau hoàn thành có thể trở lại ACTIVE/OVERDUE. Status được tính tại mỗi lần đọc theo ngày Việt Nam, không cần job hoặc sửa DB. Phiên test tự động dùng Clock để chứng minh quá hạn; không cần đổi giờ máy của bạn.

### 6. Archive và giữ lịch sử

POST `/api/v1/goals/{id}/archive` body `{"version":<version hiện tại>}` khi còn phân bổ →409 CONCURRENT_MODIFICATION. RELEASE hết **currentAmount của chính goal đó** bằng key mới; GET lại goal/version rồi archive →200, archivedAt có timestamp UTC.

GET `/api/v1/goals` mặc định ẩn goal archive; `?includeArchived=true` thấy lại; detail và entries vẫn đọc được. archivedAt độc lập status, không có enum ARCHIVED. Goal đã archive chặn PATCH/entry mới cho đến khi restore bằng409; replay entry thành công cũ vẫn trả snapshot gốc. Archive lại với version hiện tại là no-op200; version cũ409. Có thể khôi phục bằng POST /goals/{id}/restore với version mới nhất; xem T08_RESTORE.md.

Ví đóng chặn create goal/PATCH/entry; lịch sử vẫn đọc được. Một goal net0 có thể archive cả khi ví đã đóng, vì thao tác chỉ lưu trữ metadata, không ghi tiền. Ví đang có tiền/phân bổ vẫn không đóng được theo T05.

## Các file và vai trò

Đường dẫn Java dưới đây tính từ `backend_app/src/main/java/com/rinminh/backend_app/`:

| File/nhóm | Vai trò |
|---|---|
| saving/controller/GoalController,GoalEntryController | 7 HTTP operation, strict query/header/body, principal |
| saving/dto/request/CreateGoalRequest,UpdateGoalRequest,ArchiveGoalRequest,CreateGoalEntryRequest | Input đúng frozen schema, Unicode length, money string, strict version |
| saving/dto/response/GoalResponse,GoalListResponse,GoalEntryResponse,GoalEntryPageResponse | Output DTO, ID/tiền string, UTC, page riêng |
| saving/service/GoalService | Facade tạo goal/entry, hash key và replay sau rollback collision |
| saving/service/GoalWriteService | READ_COMMITTED; khóa wallet trước goal, kiểm bất biến, write/key cùng commit |
| saving/service/GoalQueryService,GoalEntryService | Snapshot REPEATABLE_READ, status/progress/remaining và lịch sử |
| saving/repository/GoalRepository,GoalEntryRepository,GoalQueryRepository | Persistence/lock, SUM riêng theo goal, paging SQL owner-scoped |
| saving/entity/SavingsGoal; saving/enums/GoalStatus | Thêm replace/archive không đổi wallet; enum status tính động |
| wallet/repository/WalletRepository; service/WalletAccessService | Thêm lookup ownedMany lấy ví theo lô qua public service |
| common/config/SecurityConfig | Cho 7 operation T08 yêu cầu JWT, giữ route task sau deny |
| src/test/.../saving/SavingFlowIT.java | HTTP/MySQL thật, tiền/quyền/rollback/idempotency/concurrency |
| 4 IT auth/wallet/transaction/transfer hiện có | Probe route chưa triển khai chuyển sang overview T09 |
| documents/backend/contracts | 7 implementation statuses, mô tả, regenerated types và check:saving-runtime; shape v1.0.0 giữ nguyên |

Không đổi V1–V4, pom/dependency, properties, Compose, .env hoặc helper start-local.ps1.

## Transaction và giới hạn

Create goal/entry: replay → reserve key → khóa ví → (entry: khóa goal) → kiểm tra → insert/flush → snapshot response → complete key → commit. Unique key conflict rollback hoàn tất rồi facade đọc replay. Deadline được kiểm sau replay để retry thành công cũ không hỏng khi ngày đã qua. Lỗi không giữ key.

Goal walletId bất biến; đọc pointer scalar trước khi khóa, không load entity stale. PATCH/archive cũng khóa wallet trước goal nên không có đường khóa ngược. Archive đợi allocator rồi kiểm net; allocation đợi archive rồi kiểm archivedAt. Allocation dùng cùng wallet lock với expense/transfer/close nên không vượt available khi ghi đồng thời.

Version bảo vệ metadata name/target/deadline/archive. Entries không đổi version metadata; mọi ghi entry vẫn tuần tự dưới wallet/goal lock. Current/progress/available là số liệu động, không phải snapshot được bảo vệ bởi version cũ trên mobile; cần GET để xem số mới. progress dùng BigDecimal, HALF_UP 2 chữ số, có thể vượt100. Target input<=15digits không giới hạn tổng target của các goal bởi balance.

Giữ mã lỗi v1 sẵn có: sai kind REGULAR/deadline range →400 INVALID_REQUEST; sai ngày →400 INVALID_DATE_FORMAT; foreign/missing404; thiếu available hoặc release vượt net goal →409 INSUFFICIENT_AVAILABLE_BALANCE (message phân biệt); goal archive còn tiền/đã archive/ví đóng →409 CONCURRENT_MODIFICATION; version cũ409 STALE_RESOURCE. Không thêm error code/schema/version.

Chỉ backend local/MySQL biệt lập được kiểm thử. Chưa chạy Android/staging, thao tác browser hoặc ghi demo lên volume dev, benchmark/EXPLAIN dataset lớn, multi-replica/crash DB. T09 overview/monthly và T10 voice chưa triển khai. Dừng sau T08.
