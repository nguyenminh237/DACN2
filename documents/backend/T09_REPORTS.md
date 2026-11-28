# T09 — Tổng quan và báo cáo tháng

Backend thực tế `backend_app/`, contract1.1.0. T09 triển khai2 operation đã có trong contract, không tạo bảng/report entity hoặc thay schema. [Bằng chứng kiểm thử](T09_VERIFICATION.md), [trạng thái hiện hành](STATE.md).

## Hiểu dữ liệu trước khi test

| API | Tham số | Kết quả |
|---|---|---|
| GET /api/v1/overview | month bắt buộc YYYY-MM | totals hiện tại, wallets tất cả ví của owner kể cả ví đóng, monthSummary và recentTransactions |
| GET /api/v1/reports/monthly | month bắt buộc; walletId tùy chọn | income/expense/net tháng, expenseByCategory; walletId=null nghĩa tất cả ví |

Owner lấy từ JWT, không gửi userId. Tiền/ID là chuỗi. `net=income-expense`, có thể âm. Percentage là JSON number, tính BigDecimal/HALF_UP2; có thể cộng thành99.99/100.01 do làm tròn. Breakdown chỉ có các category có expense>0, sort amount DESC,categoryCode ASC để ổn định; expense0 trả[] và không chia0. Category đã inactive vẫn giữ lịch sử/label.

Số dư là **hiện tại**, không phải cuối tháng. Đổi month chỉ đổi monthSummary, không đổi totals/wallets. `recentTransactions` là **5 thu/chi chưa xóa mới nhất trên toàn bộ lịch sử**, người dùng chọn rõ28/11/2026; sort occurredOn DESC,id DESC (numeric). Không lọc recent theo tháng và không đưa transfer/goal entry vào recent. Ví đóng vẫn xuất hiện để giữ lịch sử, theo rule close thì balance/allocated0.

Báo cáo tính ngày lịch `occurredOn` trong tháng, gồm ngày đầu và cuối; không nhóm theo createdAt UTC. Không tính openingBalance/transfer/ALLOCATE/RELEASE vào thu/chi; transaction soft-deleted bị loại. Total allocated không được cộng thêm vào tài sản. Money response tối đa19digits; tổng nhiều row vượt giới hạn contract trả500 an toàn, không xuất JSON sai hoặc làm tròn.

## Chạy và test Swagger

Mở Docker Desktop, chờ engine sẵn sàng. Restart app cũ bằng Ctrl+C trong đúng terminal rồi chạy:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

Health http://localhost:8081/actuator/health mong đợi200 `{"status":"UP"}`. Swagger http://localhost:8081/swagger-ui/index.html; login và Authorize bằng accessToken (không thêm chữ Bearer). Hai GET không cần Idempotency-Key. Nếu chạy port khác, đổi URL tương ứng; không reset volume.

### 1. Kiểm tra trên dữ liệu của bạn

GET `/api/v1/overview`, month=`2026-11`. Mong đợi200, có4 field:

```json
{
  "totals": {
    "balance": "0",
    "allocated": "0",
    "available": "0",
    "currency": "VND"
  },
  "wallets": [],
  "monthSummary": {
    "month": "2026-11",
    "income": "0",
    "expense": "0",
    "net": "0"
  },
  "recentTransactions": []
}
```

Đây là ví dụ tài khoản chưa có ví; dữ liệu thực wallets/totals/summary/recent phụ thuộc tài khoản. Kiểm totals bằng tổng balance/allocated/available của wallets ngay trong **cùng response**; nhiều GET riêng có thể khác nhau khi đang có ghi mới.

GET `/api/v1/reports/monthly`, month=`2026-11`, bỏ trống/không gửi walletId để tổng tất cả ví. Điền walletId thực tế để xem riêng một ví. ID foreign/missing404; ví thuộc bạn nhưng tháng trống trả200/0/[]; ví đã đóng vẫn xem lịch sử được. Swagger bỏ tham số tùy chọn nếu không muốn lọc, không gửi walletId="".

### 2. Bộ số liệu dễ tính tay

Nên dùng tài khoản thử riêng, tạo3 ví mới qua T05 để số tổng toàn tài khoản không lẫn lịch sử cũ. Mỗi POST create wallet/transaction/transfer/goal/entry dùng key UUIDv4 mới; ID trong các body phải là ID thực từ response. T09 chỉ đọc, không tự tạo dữ liệu demo lên DBdev.

| Ví | Kind | OpeningBalance |
|---|---|---:|
| BIDV thử T09 | SAVINGS | "300000" |
| MB thử T09 | REGULAR | "500000" |
| Cash thử T09 | REGULAR | "200000" |

Tạo các transactions qua `POST /api/v1/transactions`:

| Ví | Type | Amount | Category | occurredOn |
|---|---|---:|---|---|
| BIDV | INCOME | "100000" | SALARY | 2026-11-01 |
| BIDV | EXPENSE | "50000" | FOOD | 2026-11-02 |
| MB | EXPENSE | "30000" | TRANSPORT | 2026-11-03 |
| Cash | EXPENSE | "20000" | FOOD | 2026-11-04 |
| Cash | INCOME | "70000" | SALARY | 2026-10-31 |

Ví dụ body khoản chi BIDV (thay walletId):

```json
{
  "walletId": "1",
  "type": "EXPENSE",
  "amount": "50000",
  "categoryCode": "FOOD",
  "occurredOn": "2026-11-02",
  "source": "MANUAL",
  "note": "Chi thử báo cáo"
}
```

Tiếp theo chuyển100000 MB→BIDV qua T07 (occurredOn2026-11-05). Tạo goal trong BIDV qua T08, target500000/deadline2027-12-31; ALLOCATE100000, ALLOCATE50000 rồi RELEASE30000. Khi thực hiện sau deadline mẫu hãy chọn ngày hợp lệ. Không dùng ví REGULAR tạo goal.

GET overview month2026-11, mong đợi:

| Field | Giá trị |
|---|---:|
| totals.balance | "1070000" |
| totals.allocated | "120000" |
| totals.available | "950000" |
| monthSummary.income | "100000" |
| monthSummary.expense | "100000" |
| monthSummary.net | "0" |

Ví BIDV balance450000/allocated120000/available330000; MB370000/0/370000; Cash250000/0/250000. Thu tháng10 là70000 nhưng vẫn nằm trong balance hiện tại. Transfer100000 chỉ đổi vị trí tiền, không tăng income/expense.

GET monthly month2026-11, bỏ walletId:

```json
{
  "month": "2026-11",
  "walletId": null,
  "income": "100000",
  "expense": "100000",
  "net": "0",
  "expenseByCategory": [
    { "categoryCode": "FOOD", "label": "Ăn uống", "amount": "70000", "percentage": 70 },
    { "categoryCode": "TRANSPORT", "label": "Di chuyển", "amount": "30000", "percentage": 30 }
  ]
}
```

Label thực tế lấy từ danh mục seed, dùng categoryCode/amount/percentage để đối chiếu; JSON trên minh họa. Filter walletId=BIDV →income100000/expense50000/net50000, FOOD100%. Chọn2026-10 →income70000/expense0/net70000/breakdown[]; overview vẫn balance1070000. Chọn tháng chưa có dữ liệu →summary0 nhưng recent vẫn là5 thu/chi toàn lịch sử, không transfer/entry.

### 3. Thử cập nhật/xóa và lỗi

- Sửa amount/category/occurredOn/wallet của transaction qua T06 bằng version mới nhất, GET report lại: tiền chuyển đúng tháng/ví/category mới, không cache total cũ. Xóa expense qua T06 →báo cáo và recent không còn khoản đó, tiền khả dụng tăng; lịch sử DB soft delete được giữ.
- Bỏ month →400 INVALID_REQUEST; month=2026-13/2026-1/0000-01 →400 INVALID_DATE_FORMAT. Unknown/duplicate params400; overview không nhận walletId/page/sort. Monthly walletId0/sai dạng400, foreign/missing404.
- Thiếu/hết JWT →401; login/refresh rồi Authorize lại. Voice task sau vẫn chưa triển khai/deny. Không gọi POST để xem báo cáo; đây là2 GET.

## File và cách hoạt động

Đường dẫn tính từ `backend_app/src/main/java/com/rinminh/backend_app/`:

| File/nhóm | Vai trò |
|---|---|
| report/controller/ReportController |2 route, parse month bắt buộc/query strict/walletId, principal |
| report/service/ReportService | Snapshot read-only REPEATABLE_READ, tổng các ví, mapping BigDecimal/tỷ lệ và response |
| report/repository/ReportRepository |2 SQL aggregate tháng/category, bind owner/date/wallet, không ghi bảng |
| report/dto/response/OverviewResponse,OverviewTotalsResponse,MonthSummaryResponse,MonthlyReportResponse,ExpenseCategoryTotalResponse | JSON đúng contract; money string và percentage number |
| transaction/service/TransactionQueryService.recent; repository/TransactionQueryRepository.recent | Public service lấy5 transaction/labels một query, không gọi detail theo từng row |
| common/config/SecurityConfig | Mở đúng2 GET có JWT/session |
| src/test/.../report/ReportFlowIT | HTTP/MySQL fixture, snapshots/latches, precision/owner/date/10k rows/query plan |
| 5 IT auth/wallet/transaction/transfer/saving hiện có | Probe chưa triển khai chuyển sang POST voice T10 |
| contracts/openapi.json và openapi.generated.ts/tooling |2 implementation statuses/mô tả/types comments; check:report-runtime; structural shape/version giữ1.1.0 |

Overview gọi WalletService.list(owner,true) lấy ví và số dư theo lô rồi một SUM tháng và một query recent. Monthly gọi kiểm owner khi filter, một SUM và một GROUP BY category. Tất cả cùng snapshot service ngoài; không REQUIRES_NEW, không khóa ghi/report entity/cache. SQL tháng dùng occurred_on >=start AND <=endOfMonth; không bọc cột bằng MONTH()/YEAR() để giữ khả năng dùng index. Không JOIN entries/transfers vào transactions rồi SUM gây nhân tiền. Label lấy JOIN nhiều-một, không N+1 theo item.

Index hiện có được rà bằng EXPLAIN trên database test; kết quả và giới hạn tại T09_VERIFICATION.md. Không sửa migration đã áp. T09 không sửa writer tiền/auth policy/helper/pom/Compose/.env hoặc triển khai voice. Chưa kiểm Android/staging/click browser/dev flow; dừng sau T09.
