# T06 — thu/chi thủ công

Backend thực tế: `backend_app/`, package `com.rinminh.backend_app`. Giữ Spring Boot3.2.3, Java21, MySQL8.0.36, migration V1–V4 và contract v1.0.0 frozen. T06 thêm5 operation thu/chi; không triển khai transfer, savings, report hoặc voice. Kết quả kiểm tra ở [T06_VERIFICATION.md](T06_VERIFICATION.md).

## API và quy tắc

| Method | Path | Kết quả |
|---|---|---|
| POST | `/api/v1/transactions` | 201, tạo INCOME/EXPENSE; bắt buộc Idempotency-Key UUIDv4 |
| GET | `/api/v1/transactions` | 200, items/page/size/totalElements/totalPages |
| GET | `/api/v1/transactions/{id}` | 200 chi tiết; foreign/missing/deleted404 |
| PATCH | `/api/v1/transactions/{id}` | 200, thay toàn bộ form và kiểm version |
| DELETE | `/api/v1/transactions/{id}?version=...` | 204 không body, xóa mềm; gọi lần hai404 |

Owner lấy từ access token/session. Không gửi userId, balance, deletedAt hoặc timestamps. ID/tiền JSON là chuỗi; version/page/size/totalPages là số nguyên, totalElements là chuỗi. Amount1–999999999999999 VND, không dấu phân cách. Chỉ INCOME/EXPENSE; source MANUAL/VOICE chỉ là nhãn và bất biến sau tạo, không chứng minh AI đã được dùng.

OccurredOn đúng YYYY-MM-DD, từ1900-01-01 đến hôm nay tại Asia/Ho_Chi_Minh; timestamp kỹ thuật UTC. Ngày sai định dạng hoặc không tồn tại400 INVALID_DATE_FORMAT; trước1900 là400 INVALID_REQUEST; tương lai422 FUTURE_TRANSACTION_DATE. Note tối đa255 Unicode codepoints, giữ nguyên nội dung; create có thể bỏ hoặc null, PATCH phải có key note và được null để xóa ghi chú. PATCH không nhận source.

Category phải tồn tại/active và phù hợp type:422 INVALID_CATEGORY hoặc CATEGORY_TYPE_MISMATCH. Ví phải cùng owner và chưa đóng. Ví đóng chặn ghi/sửa/xóa bằng409 CONCURRENT_MODIFICATION với thông báo chọn ví active; lịch sử không bị xóa và vẫn đọc được. Giữ các mã lỗi có sẵn, không thêm mã sau freeze. Stale version409 STALE_RESOURCE, thiếu khả dụng409 INSUFFICIENT_AVAILABLE_BALANCE, vượt precision tổng409 CONCURRENT_MODIFICATION. Không lộ SQL hoặc rejected values trong error JSON.

## Tự kiểm tra trong Swagger

Mở Docker Desktop, chờ engine chạy; khởi động lại app để tải code mới:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1
```

Health `http://localhost:8080/actuator/health` phải200/statusUP. Mở `http://localhost:8080/swagger-ui/index.html`, login và Authorize bằng access token theo [SWAGGER_TEST.md](SWAGGER_TEST.md). Mỗi API chọn Try it out → điền dữ liệu → Execute. Nếu401 sau một thời gian, refresh/đăng nhập lại và cập nhật Authorize. Không chia sẻ ảnh token.

### 1. Chuẩn bị một ví để dễ đối chiếu

Tạo ví riêng tên "Ví thử T06", kind REGULAR, openingBalance="300000" theo [T05_WALLETS.md](T05_WALLETS.md). Nếu tên đã dùng, chọn tên khác. Giữ ví/database hiện có, không reset volume. Mỗi lệnh tạo mới dùng UUID mới:

```powershell
[guid]::NewGuid().ToString()
```

Lưu id ví thực tế; trong ví dụ dưới, thay "1" bằng id đó. Các số dư mong đợi giả sử ví mới chưa có giao dịch/phân bổ khác. Bạn cũng có thể dùng BIDV đang có, nhưng phải đối chiếu với số dư hiện tại của nó.

### 2. Tạo khoản chi

POST transactions với Idempotency-Key mới, body:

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

Nếu thử trước ngày ví dụ, thay occurredOn bằng hôm nay hoặc ngày quá khứ hợp lệ. Mong đợi201, có id/version=0/categoryLabel/walletName/note/UTC timestamps, không có owner hoặc entity metadata ngoài contract. GET wallet: balance=available="250000", allocated="0". Giữ key và body gốc để thử retry.

### 3. Danh sách, lọc và chi tiết

GET transactions: mặc định page0/size20, sort occurredOn DESC rồi id DESC. Thử các query trong Swagger:

```text
walletId=<id ví>&type=EXPENSE&categoryCode=FOOD
from=2026-11-01&to=2026-11-26&page=0&size=20
```

Có thể kết hợp tất cả các filter. From/to bao gồm cả hai ngày biên; bỏ một đầu để lọc một phía, bỏ cả hai để lấy mọi ngày. From>to400. Chỉ các bản ghi chưa xóa thuộc owner hiện tại được tính. Page ngoài khoảng trả items=[] nhưng vẫn có tổng theo filter; không có kết quả thì totalElements="0", totalPages=0. Size1–100, page0–2147483647; không hỗ trợ sort tùy ý/unknown/duplicate query. Wallet filter foreign/missing404; ví đóng vẫn lọc lịch sử được. CategoryCode hợp lệ về cấu trúc nhưng không khớp dữ liệu trả danh sách rỗng; vẫn đọc được lịch sử dùng category đã inactive.

GET transactions/{id} với id giao dịch vừa tạo:200, khớp list. Không nhầm transaction id và wallet id; hai loại có thể trùng số nhưng là resource khác nhau.

### 4. Sửa khoản chi và thử stale version

PATCH bằng id giao dịch, đủ form, dùng version từ lần đọc gần nhất:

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

Mong đợi200, amount="80000", note=null, version tăng thành1; source vẫn MANUAL. GET wallet: balance=available="220000". Gửi version0 lần nữa:409 STALE_RESOURCE. Thử bỏ note hoặc thêm source:400. Đổi type sang INCOME nhưng giữ FOOD:422 CATEGORY_TYPE_MISMATCH; đổi category phù hợp nếu thực sự muốn đổi type.

### 5. Xóa mềm

DELETE transactions/{id}, điền query version hiện tại (ví dụ1), **không có request body**. Mong đợi204 không body, GET wallet trở lại300000. GET giao dịch404, list không có giao dịch đó; DELETE lần hai404. DB vẫn giữ row/deleted_at/version/lịch sử; không hard-delete.

### 6. Kiểm tra idempotency

Gửi lại POST bước2 với **đúng key và body gốc**:201 và cùng id/response gốc; không ghi thêm khoản chi, kể cả giao dịch đó đã được sửa/xóa. Đây là snapshot thành công ban đầu; GET detail vẫn404 nếu giao dịch đã xóa. GET wallet phải giữ300000 sau bước5. Đổi amount nhưng giữ key:409 IDEMPOTENCY_KEY_REUSED. Lệnh tạo mới phải dùng key mới; lỗi nghiệp vụ không chiếm key, có thể sửa điều kiện rồi retry cùng key/body.

### 7. Chặn xóa/sửa khoản thu đã được dùng

Tạo thêm ví thử openingBalance="0". Tạo INCOME100000/category SALARY rồi EXPENSE80000/category FOOD, mỗi lệnh có key mới. GET wallet còn20000.

- DELETE khoản thu bằng version hiện tại:409 INSUFFICIENT_AVAILABLE_BALANCE; khoản thu vẫn còn.
- PATCH khoản thu giảm amount xuống50000 (gửi đủ form/note/version):409; dữ liệu không đổi.
- Xóa khoản chi trước:204, ví trở lại100000. Sau đó có thể xóa khoản thu, ví về0.

Khả dụng cũng trừ phần đã phân bổ cho goal. T06 kiểm tra bằng fixture trong MySQL test; chưa có endpoint tạo/allocate goal để tự thao tác bằng Swagger (T08).

### 8. Thử đổi ví khi sửa

Tạo một khoản chi50000 ở ví A có300000, và ví B có100000. PATCH khoản chi, thay walletId thành B, giữ các trường hợp lệ/version hiện tại. Mong đợi200: ví A trở về300000, B còn50000. Nếu B chỉ có10000 thì409, cả hai ví và giao dịch giữ nguyên. Không dùng thao tác này làm API chuyển tiền: đây là sửa ví của một khoản thu/chi; transfer riêng thuộc T07.

Có thể thử thêm: amount dạng số hoặc0 →400; category sai →422; occurredOn ngày mai →422; tài khoản khác dùng transaction/wallet id của bạn →404; không có token →401. Các request lỗi không làm đổi số dư.

## Vai trò file

Đường dẫn Java dưới đây tính từ `backend_app/src/main/java/com/rinminh/backend_app/`.

| File | Vai trò |
|---|---|
| transaction/controller/TransactionController | Năm route, principal, header/query/path và validate DTO |
| transaction/dto/request/CreateTransactionRequest | Input tạo, amount/ID string, type/source, note optional |
| transaction/dto/request/UpdateTransactionRequest | Form PATCH đầy đủ, note required nullable, version integer, không có source |
| transaction/dto/response/TransactionResponse | Chi tiết thu/chi kèm tên ví/danh mục, tiền/ID string và timestamps |
| transaction/dto/response/TransactionPageResponse | List wrapper đúng contract, không trả Spring Page |
| transaction/service/TransactionService | Facade ngoài transaction lỗi để replay sau unique rollback |
| transaction/service/TransactionWriteService | Transaction READ_COMMITTED cho create/update/delete; điều phối ví/category/balance/idempotency |
| transaction/service/TransactionQueryService | Owner-scoped detail/list, read-only REPEATABLE_READ snapshot |
| transaction/repository/TransactionRepository | Scalar wallet pointer, lock giao dịch chưa xóa, ghi entity |
| transaction/repository/TransactionQueryRepository | SQL bind parameters, JOIN label/owner, filter/sort/count/page; không N+1 theo item |
| transaction/entity/FinancialTransaction | replace form và softDelete; giữ source bất biến và @Version |
| wallet/service/WalletAccessService | Thêm khóa ví active/cùng owner theo ID tăng dần |
| wallet/service/WalletBalanceService | Kiểm tra số dư cuối theo delta trên mọi ví liên quan trước ghi |
| category/service/CategoryService, repository/CategoryRepository | Public validation category tồn tại/active/phù hợp type |
| common/util/DateValues, RequestValues | Parse ngày lịch nghiêm ngặt, integer/query/path có giới hạn |
| common/config/SecurityConfig | Chỉ mở thêm đúng5 operation T06 cho JWT/session hợp lệ |
| common/idempotency/service/IdempotencyService | Dùng lại thuật toán T05; chỉ cập nhật chú thích DTO flat |

`src/test/.../transaction/TransactionFlowIT` kiểm tra HTTP/MySQL thật, số dư/ownership/validation/concurrency/rollback. AuthFlowIT và WalletFlowIT đổi probe deny từ transactions sang transfers vì T06 nay đã mở. Contracts tooling thêm check:transaction-runtime; OpenAPI chỉ đổi implementation status/descriptions, regenerate types. STATE/TASKS và các tài liệu hiện hành được đồng bộ.

## Transaction và tính đúng tiền

Create: kiểm key/parse → replay → reserve placeholder → khóa ví active → validate ngày/category → tính số dư cuối → insert → lưu response snapshot → cùng commit. Mọi lỗi rollback cả ledger và idempotency; unique collision kết thúc transaction lỗi rồi facade mới đọc replay. Same owner/key dùng cho wallet và transaction khác path sẽ409. Không mở transaction mới để commit từng bước.

Update/delete đọc walletId bằng scalar projection có owner và deleted_at, không đưa entity cũ vào persistence context. Khóa các ví theo ID tăng dần (hai ví khi đổi ví), rồi khóa giao dịch, kiểm lại walletId/version. Nếu ví đã đổi trong khi chờ:409 STALE_RESOURCE, không khóa bổ sung theo thứ tự ngược. Transaction deleted trong lúc chờ:404. Ví đóng không cho sửa/xóa lịch sử.

Delta INCOME=+amount, EXPENSE=−amount. Update loại bỏ ảnh hưởng cũ và thêm ảnh hưởng mới; nếu cùng ví thì cộng hai delta trước kiểm tra. Delete áp delta ngược. Balance cuối phải>=allocated>=0, available>=0 và không vượt DECIMAL19. Không ghi balance trùng trong wallets. Row lock ví giữ đến commit nên close và các writer cùng ví thấy trạng thái nhất quán. Version của giao dịch đổi khi form thực sự thay đổi hoặc xóa mềm; wallet.version là metadata ví, không phải số thứ tự mọi thay đổi ledger.

Backdate chỉ kiểm số dư hiện tại trên toàn bộ ledger, không áp quy tắc không âm tại từng ngày trong quá khứ. Read list dùng snapshot cho count/items; SQL chỉ nối quan hệ nhiều-một để lấy labels, không join nhân tổng. Giá trị query luôn bind parameters, sort cố định, không chèn input vào tên cột/SQL.

## Giới hạn và điểm dừng

Chỉ T06. Chưa kiểm chứng thao tác Android/mobile nhập tay end-to-end, staging/máy thứ hai hoặc tải lớn; hướng dẫn Swagger không thay cho bằng chứng Android. Không tự tạo dữ liệu demo trên volume dev. Test allocation/transfer dùng SQL fixture biệt lập để bảo vệ số dư, không phải triển khai T07/T08. Xem [bằng chứng kiểm tra](T06_VERIFICATION.md). Không tự chuyển T07.
