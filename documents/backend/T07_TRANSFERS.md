# T07 — chuyển ví và activity timeline

Backend thực tế `backend_app/`, package `com.rinminh.backend_app`. Giữ Boot3.2.3/Java21/MySQL8.0.36, V1–V4 và contract1.0.0 frozen. Chỉ T07; chưa làm goal/entries T08 hoặc overview/monthly reports T09. Bằng chứng kiểm tra tại [T07_VERIFICATION.md](T07_VERIFICATION.md).

## API đã thêm

| Method | Path | Kết quả |
|---|---|---|
| POST | `/api/v1/transfers` | 201 TransferResponse; bắt buộc Idempotency-Key UUIDv4 |
| GET | `/api/v1/transfers` | 200 TransferPage, filter/paging lịch sử |
| GET | `/api/v1/activities` | 200 ActivityPage, gộp INCOME/EXPENSE/TRANSFER |

Tất cả yêu cầu access token/session active. Hai ví khác nhau, cùng principal, active, VND; amount dương và chỉ chuyển phần available của ví nguồn. Không phí, không tạo income/expense để biểu diễn hai đầu transfer. Amount/ID là JSON string; note optional/null, tối đa255 Unicode codepoints. Input tiền tối đa15 chữ số, response theo precision19; occurredOn1900-01-01..hôm nay Việt Nam theo Clock, timestamp UTC.

Transfer append-only theo D07/D21 đã xác nhận. Không có GET detail/PATCH/DELETE transfer; bản ghi được đọc từ list/timeline. Sửa sai bằng transfer ngược với key mới và vẫn đủ available. Không tự nâng phiên bản API hoặc thêm mã lỗi: cùng ví400 INVALID_REQUEST, foreign/missing404, ví đóng/overflow409 CONCURRENT_MODIFICATION, thiếu available409 INSUFFICIENT_AVAILABLE_BALANCE, malformed date400 INVALID_DATE_FORMAT, trước1900 là400 INVALID_REQUEST, tương lai422 FUTURE_TRANSACTION_DATE. Lỗi không ghi dữ liệu hoặc chiếm key.

## Tự kiểm tra bằng Swagger

### 1. Khởi động và chuẩn bị

Mở Docker Desktop, chờ engine sẵn sàng. Dừng app cũ bằng Ctrl+C/IDE Stop để tránh gọi nhầm source cũ. Có thể dùng cổng8081 theo helper đã sửa:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

Health `http://localhost:8081/actuator/health` phải200/statusUP. Mở `http://localhost:8081/swagger-ui/index.html`, đăng nhập và Authorize bằng access token. Nếu chọn cổng khác, đổi toàn bộ URL tương ứng. Xem [SWAGGER_TEST.md](SWAGGER_TEST.md) cho register/login/refresh/logout. Chỉ mở GET activities trong nhóm **report**; overview/monthly vẫn chưa triển khai.

Để số dư dễ đối chiếu, tạo ba ví thử bằng API T05, tên chưa dùng, mỗi lệnh dùng UUID mới:

| Tên ví thử | Opening balance | Ký hiệu ID |
|---|---|---|
| BIDV T07 | "300000" | D |
| MB T07 | "500000" | S |
| Tiền mặt T07 | "200000" | C |

Chọn REGULAR hoặc SAVINGS theo nhu cầu; ví dụ này không có phân bổ. Giữ dữ liệu/volume hiện tại; nếu tài khoản đã có ví khác thì tổng toàn tài khoản còn có phần của ví cũ. Tổng **ba ví thử này** ban đầu là1000000. Có thể dùng ví đã có, nhưng phải tính kỳ vọng theo số dư thực tế.

Sinh key trong PowerShell rồi dán vào header Idempotency-Key của Swagger:

```powershell
[guid]::NewGuid().ToString()
```

### 2. Chuyển100000 từ MB sang BIDV

Trong nhóm transfer, POST `/api/v1/transfers`, Try it out, key mới. Thay id ví dụ bằng **S và D thực tế**, không mặc định ID theo tên/ngân hàng:

```json
{
  "sourceWalletId": "2",
  "destinationWalletId": "1",
  "amount": "100000",
  "occurredOn": "2026-11-27",
  "note": "Chuyển thử MB sang BIDV"
}
```

Có thể dùng ngày quá khứ hợp lệ hoặc hôm nay, không ngày mai. Mong đợi201, response gồm id/sourceWalletId/destinationWalletId/amount/occurredOn/note/createdAt; không có version hoặc hai transaction thu/chi.

GET chi tiết từng ví: MB400000, BIDV400000, Tiền mặt200000; tổng ba ví vẫn1000000. Available giảm/tăng100000 tương ứng; allocated không đổi. GET transactions không có khoản thu/chi mới do transfer này.

### 3. Retry và key khác nội dung

Giữ **đúng key/body gốc**, Execute lại:201 cùng transfer id/response, số dư vẫn400000/400000/200000. Thay amount nhưng giữ key:409 IDEMPOTENCY_KEY_REUSED. Nếu muốn thao tác mới phải có key mới. Cùng key đã dùng cho wallet hoặc transaction cũng không được tái sử dụng cho transfer của cùng owner, vì hash có cả method/path.

### 4. List transfer

GET `/api/v1/transfers`, mặc định page0/size20. Items có transfer vừa tạo, totalElements là string. Sort cố định occurredOn DESC,id DESC.

- walletId=S: có transfer vì S là nguồn.
- walletId=D: cũng có cùng transfer vì D là đích.
- walletId=C: không có transfer thử này.
- from=2026-11-27,to=2026-11-27: gồm ngày biên. Thay bằng ngày bạn đã gửi ở bước2.
- page99 khi dữ liệu ít: items=[] nhưng tổng theo filter vẫn giữ. Size1–100; from>to/unknown/duplicate query hoặc sort tùy ý400.

Một transfer chỉ xuất hiện **một lần trong mỗi kết quả query**, không nhân đôi thành hai dòng khi không filter ví. Wallet filter foreign/missing404; ví đóng vẫn đọc được lịch sử.

### 5. Activity timeline

Nhóm report, GET `/api/v1/activities`:

```json
{
  "items": [
    {
      "kind": "TRANSFER",
      "record": {
        "id": "ID_TRANSFER_THUC_TE",
        "sourceWalletId": "2",
        "destinationWalletId": "1",
        "amount": "100000",
        "occurredOn": "2026-11-27",
        "note": "Chuyển thử MB sang BIDV",
        "createdAt": "THOI_GIAN_UTC_THUC_TE"
      }
    }
  ],
  "page": 0,
  "size": 20,
  "totalElements": "1",
  "totalPages": 1
}
```

Đây là minh họa cấu trúc; ID/timestamp/total thực tế phụ thuộc dữ liệu. Nếu tài khoản có thu/chi khác thì timeline còn có chúng.

- kind=TRANSFER: chỉ transfer, mỗi transfer một item.
- kind=INCOME hoặc EXPENSE: chỉ thu/chi tương ứng, không có transfer.
- walletId=S hoặc D: cùng transfer match một trong hai đầu; không tạo hai item.
- Tạo thử thu/chi qua T06: timeline có `{kind:"INCOME"|"EXPENSE",record:TransactionResponse}` với kind bằng record.type. Xóa mềm thu/chi: item đó biến mất; transfer không bị ảnh hưởng.

Timeline sort **occurredOn DESC, createdAt DESC, kind ASC, recordId DESC**. ID trong hai bảng có thể trùng; nhận diện item bằng cả kind và record.id. Không tự đổi timeline sort thành sort của list transfer. Goal allocations không nằm trong timeline; chưa có API allocate T08 để tự thử, phần loại bỏ allocation đã có fixture test riêng.

### 6. Thử thiếu tiền, quyền và chuyển ngược

Sau bước2, nguồn MB available400000: thử chuyển400001 bằng key mới →409 INSUFFICIENT_AVAILABLE_BALANCE, cả hai ví giữ nguyên. Source và destination cùng id →400. Ngày mai →422. Amount dạng số thay vì string hoặc amount="0" →400. ID ví của account khác →404.

Đóng ví chỉ khi balance=allocated=0 theo T05; source hoặc destination đã đóng →409 CONCURRENT_MODIFICATION. Không cần xóa dữ liệu để thử lại. Tiền đã allocated trong SAVINGS không được chuyển; kiểm tra này đã có MySQL fixture tests, API allocate thuộc T08.

Muốn hoàn tác transfer thử: POST **key mới**, source=D,destination=S,amount="100000", ngày hợp lệ, note mô tả chuyển ngược. Mong đợi201 với **id mới**; MB500000, BIDV300000, cash200000; lịch sử vẫn có cả hai transfer. Không có API sửa/xóa transfer cũ. Nếu BIDV đã chi/phân bổ tiền thì chuyển ngược vẫn phải đủ available.

## Vai trò file

Đường dẫn Java tính từ `backend_app/src/main/java/com/rinminh/backend_app/`.

| File/nhóm | Vai trò |
|---|---|
| transfer/controller/TransferController | POST/GET transfer, principal/header/validation |
| transfer/dto/request/CreateTransferRequest | ID/amount string, ngày và note optional |
| transfer/dto/response/TransferResponse, TransferPageResponse | Response đúng frozen contract, không trả entity |
| transfer/service/TransferService | Facade ngoài write transaction, chuẩn hóa key/hash và replay sau rollback |
| transfer/service/TransferWriteService | Một READ_COMMITTED transaction cho khóa hai ví, invariants, insert transfer và complete key |
| transfer/service/TransferQueryService | Read snapshot và kiểm wallet filter thuộc owner |
| transfer/repository/TransferRepository | Insert/flush entity Transfer đã có ở T03 |
| transfer/repository/TransferQueryRepository | Owner-scoped SQL, OR hai đầu ví, filter/count/page và sort cố định |
| report/controller/ActivityController, service/ActivityService | Chỉ GET activities, read-only snapshot; không có report T09 |
| report/repository/ActivityRepository | UNION ALL hai nguồn ledger, mỗi transfer một dòng, không allocation/deleted transaction |
| report/enums/ActivityKind | INCOME/EXPENSE/TRANSFER dùng cho filter và wrapper |
| report/dto/response/ActivityResponse | Sealed interface cho hai shape record theo contract |
| report/dto/response/TransactionActivityResponse, TransferActivityResponse | Bảo vệ kind/record đúng loại, reuse TransactionResponse/TransferResponse |
| report/dto/response/ActivityPageResponse | Items và metadata page, totalElements string |
| common/util/LedgerQuery | Parse chung query page/size/date/wallet, từ chối unknown/duplicate/invalid values |
| common/config/SecurityConfig | Chỉ mở thêm3 operation T07; route transfer detail/PATCH/DELETE và task sau vẫn deny |

Không sửa Transfer entity, WalletAccessService/WalletBalanceService, idempotency service, migration, pom hoặc helper port; dùng lại cơ chế T05–T06. Test mới `src/test/.../transfer/TransferActivityIT`; AuthFlowIT/WalletFlowIT/TransactionFlowIT đổi probe deny từ transfers sang goals T08. Contracts tooling thêm check:transfer-runtime, metadata/descriptions và types regenerate. STATE/TASKS/DECISIONS/changelog và tài liệu hiện hành được cập nhật.

## Transaction và query

Create: parse/key/hash → replay → reserve placeholder → khóa hai ví cùng owner/active theo ID tăng dần → validate ngày → checkChanges với source −amount/destination +amount → insert **một** transfer → complete response snapshot → commit. Không ghi hai transaction thu/chi hoặc hai cột balance thủ công. Nếu lỗi sau insert, transfer/key rollback và cả hai số dư quay lại vì balance tính từ ledger. Unique collision phải kết thúc transaction lỗi trước khi facade đọc replay; không bắt lỗi rồi dùng tiếp transaction rollback-only.

Khóa ví dùng chung với thu/chi/close nên các writer cùng ví được tuần tự hóa. Transfer A→B và B→A đều khóa minID rồi maxID. Không gọi provider hoặc transaction riêng trong critical section. Tiền VND được schema/check/currency server hiện có bảo đảm; không có currency/fee từ body. Bất biến cuối mỗi ví: balance>=allocated>=0,available>=0, không vượt DECIMAL19; tổng transfer delta bằng0.

GET list/timeline dùng read-only REPEATABLE_READ để count/items cùng snapshot. Transfer SQL kiểm cả owner ví nguồn và đích, tránh lộ counterpart ngay cả khi fixture SQL bị sai owner. Timeline nối quan hệ nhiều-một lấy wallet/category labels, dùng UNION ALL và filter bind params trong từng nhánh. Không gọi service theo từng item, không thêm bảng activity hoặc query ghi ở report. History giữ category inactive, ví đóng và transfer append-only; transaction deleted_at khácnull bị loại.

## Điểm dừng

Chỉ T07. Chưa Android/staging/máy thứ hai, benchmark dataset lớn/EXPLAIN hoặc click Swagger browser. Phiên này không đọc .env/ghi dữ liệu thử vào volume dev. Goal/allocation trong IT là SQL fixture để kiểm available/exclusion, không phải module T08. Monthly totals của report T09 chưa có API để kiểm chứng; T07 đã kiểm tra transfer không tạo income/expense rows và không xuất hiện trong activity INCOME/EXPENSE. Xem [bằng chứng](T07_VERIFICATION.md). Không tự chuyển T08.
