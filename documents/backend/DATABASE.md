# Thiết kế database

Checkpoint hiện hành T10 (28/11/2026): **adapter + stub503 đã hoàn thành backend local; chưa tích hợp STT/NLP/LLM thật**. Người dùng chọn WAV PCM16 mono16kHz/30giây/10MiB. Contract1.1.0 giữ shape;30operation trước T10 và1voice stub. Verify199tests PASS. Xem [T10_VOICE.md](T10_VOICE.md), [T10_VERIFICATION.md](T10_VERIFICATION.md), STATE.md. Các checkpoint trước là lịch sử; dừng sau T10, không làm T11.

Checkpoint hiện hành T09 (28/11/2026): overview và báo cáo tháng/category đã triển khai backend local, contract1.1.0 giữ shape;30operation implemented/1voice planned. Verify176tests PASS. Xem [T09_REPORTS.md](T09_REPORTS.md), [T09_VERIFICATION.md](T09_VERIFICATION.md) và STATE.md. Các checkpoint cũ bên dưới là lịch sử; chưa Android/staging/dev flow. Dừng sau T09.

T08 (27/11/2026): goal/entries đã triển khai backend local, tổng27 operation; overview/monthly T09 và voice T10 chưa triển khai. Xem [T08_SAVING.md](T08_SAVING.md), [T08_VERIFICATION.md](T08_VERIFICATION.md) và STATE.md. Giữ frozen v1.0.0, V1–V4 và dữ liệu dev; chưa Android/staging. Dừng sau T08. T08 không sửa schema. Goal create khóa ví; PATCH/archive/entry đọc pointer rồi khóa wallet trước goal. ALLOCATE kiểm available; RELEASE kiểm net riêng goal; archive kiểm net0 sau chờ. Entries append-only không backdate, không có balance lưu trùng.

Trạng thái: DDL V1–V4/entity trong `backend_app/`, migration kiểm tra trên MySQL Testcontainers biệt lập. T06 có thu/chi; T07 có transfer/activity; T08 có goals/entries, không sửa/tạo migration hoặc thao tác volume dev. Xem STATE.md, [T03_DATABASE.md](T03_DATABASE.md), [T08_SAVING.md](T08_SAVING.md).

T08 đã kiểm chứng khóa wallet trước goal cho PATCH/archive/entry, create goal khóa wallet. Allocation dùng cùng wallet lock với expense/transfer/close; release kiểm net riêng goal. SUM theo goal và SUM theo wallet riêng, không join nhân tiền; snapshot query RR và wallet lookup theo lô. Version thuộc metadata, entry append-only không sửa metadata/version. Không có bảng current_amount/status hoặc balance trùng; không migration mới. Xem T08_VERIFICATION.md cho31 saving tests và giới hạn.

## Kiểu và quy ước

MySQL đề xuất 8.0.36, InnoDB, utf8mb4; khóa chính BIGINT signed AUTO_INCREMENT, API serialize string. Timestamp DATETIME(6) lưu UTC, ngày lịch DATE. Tiền DECIMAL(19,0). Enum lưu VARCHAR + CHECK, Java EnumType.STRING; không lưu ordinal.

Tên bảng/cột snake_case. Các bảng thay đổi được có version BIGINT NOT NULL DEFAULT 0 và timestamps. Constraint đặt tên rõ `fk_transactions_wallet`, `uk_wallet_owner_name`.

## Data dictionary

| Bảng | Cột cốt lõi và ràng buộc | Index / mục đích |
|---|---|---|
| users | id PK; email VARCHAR(254) NOT NULL unique sau lowercase/trim; password_hash VARCHAR(100); display_name VARCHAR(100); created_at, updated_at, version | unique(email) |
| auth_sessions | id CHAR(36) PK; user_id FK; expires_at; revoked_at nullable; created_at; last_used_at | (user_id,revoked_at), expires_at |
| refresh_tokens | id BIGINT PK; session_id FK; token_hash CHAR(64) unique; expires_at; consumed_at nullable; created_at | unique hash; (session_id,created_at) |
| wallets | id PK; user_id FK; name VARCHAR(80); kind REGULAR/SAVINGS; currency CHAR(3) CHECK VND; opening_balance DECIMAL(19,0) CHECK >=0; closed_at nullable; version, timestamps | unique(user_id,name), (user_id,closed_at) |
| categories | code VARCHAR(40) PK; type VARCHAR(10) CHECK INCOME/EXPENSE; label VARCHAR(80); display_order INT; active BOOL | (type,active,display_order) |
| transactions | id PK; wallet_id FK; category_code FK; type; amount CHECK >0; occurred_on DATE; note VARCHAR(255) nullable; source MANUAL/VOICE; deleted_at nullable; version, timestamps | (wallet_id,deleted_at,occurred_on,id), (wallet_id,category_code,occurred_on) |
| savings_goals | id PK; user_id FK; wallet_id FK bất biến; name VARCHAR(100); target_amount CHECK >0; deadline DATE; archived_at nullable; version, timestamps | (user_id,archived_at,deadline), (wallet_id,id) |
| goal_entries | id PK; goal_id FK; type ALLOCATE/RELEASE; amount CHECK >0; note VARCHAR(255) nullable; created_at | (goal_id,id) |
| transfers | id PK; source_wallet_id FK; destination_wallet_id FK; amount CHECK >0; occurred_on DATE; note VARCHAR(255) nullable; created_at; CHECK source != destination | (source_wallet_id,occurred_on,id), (destination_wallet_id,occurred_on,id) |
| idempotency_requests | id PK; user_id FK; request_key CHAR(36); request_hash CHAR(64); response_status INT; response_body JSON; created_at | unique(user_id,request_key) |

transfers đã nằm trong scope. Mỗi goal gắn một ví SAVINGS; entry suy ra ví qua goal, không lưu wallet_id dư thừa. Không có bảng draft và không có enum UNKNOWN trong transactions/transfers.

Không lưu amount tính được như balance, available, current_amount trong bảng ở giai đoạn này. Không lưu audio/transcript vào transaction. Không lưu refresh token thô, access token, API key trong DB/log.

## Quan hệ và tính toàn vẹn

~~~mermaid
erDiagram
  users ||--o{ wallets : owns
  users ||--o{ savings_goals : owns
  users ||--o{ auth_sessions : owns
  auth_sessions ||--o{ refresh_tokens : issues
  wallets ||--o{ transactions : contains
  categories ||--o{ transactions : classifies
  wallets ||--o{ savings_goals : funds
  savings_goals ||--o{ goal_entries : receives
  wallets ||--o{ transfers : source_or_destination
  users ||--o{ idempotency_requests : retries
~~~

FK kiểm tra tồn tại, không tự bảo đảm cùng owner hoặc kind=SAVINGS. Application service phải xác minh wallet/goal cùng principal và goal chỉ gắn ví SAVINGS active. DB account của ứng dụng không được cho người ngoài ghi tùy tiện.

Không cascade delete dữ liệu tài chính. FK ON DELETE RESTRICT; soft delete/archive cho nghiệp vụ đã nêu. Không xóa user ở MVP.

Category seed cố định:
- EXPENSE: FOOD (Ăn uống), TRANSPORT (Di chuyển), SHOPPING (Mua sắm), BILLS (Hóa đơn), HEALTH (Sức khỏe), EDUCATION (Giáo dục), OTHER_EXPENSE (Chi khác).
- INCOME: SALARY (Lương), BONUS (Thưởng), REFUND (Hoàn tiền), OTHER_INCOME (Thu khác).
Client dùng code ổn định, không suy luận ID số hoặc label.

## Migration T03

1. V1__users_and_auth.sql: user/session/refresh.
2. V2__wallets_and_categories.sql: wallets/categories.
3. V3__financial_records.sql: transactions, goals, entries, transfers, idempotency.
4. V4__seed_categories.sql: danh mục hệ thống, không chứa user/password.
5. Migration tiếp theo chỉ append; không sửa migration đã chạy.

T03 dùng 10 bảng/11 FK RESTRICT. Tên ví/email dùng utf8mb4_0900_as_ci: không phân biệt hoa thường, phân biệt dấu; code/enum/hash/UUID dùng ascii_bin. Enum JPA pin JDBC VARCHAR để khớp SQL, không dùng native ENUM. Version áp dụng cho users/wallets/transactions/savings_goals; session/token dự kiến dùng khóa ở service T04.

common/entity chứa metadata timestamp/ID/version dùng chung; không tạo bảng riêng. Timestamp kỹ thuật do DB sinh và ánh xạ Instant/UTC. Scalar ID liên module giữ code không có cascade write, FK DB vẫn được kiểm tra. Không tạo repository rỗng ở T03; thêm khi service dùng thực tế.

Idempotency response_status/response_body cùng nullable cho placeholder; CHECK chỉ nhận cả hai NULL hoặc status 2xx cùng JSON không NULL. Service sau này phải hoàn tất response trước commit. DECIMAL(19,0) bảo vệ precision storage; kiểm tra input nguyên/tối đa 15 chữ số vẫn thuộc DTO/service. JPA @Digits ngăn VND lẻ bị làm tròn, không thay kiểm tra API.

Hibernate `ddl-auto=validate`; Flyway sở hữu schema. Không `update`, không `create-drop` ngoài database test biệt lập. Dữ liệu demo tách khỏi migration production; tạo qua script/API trong môi trường demo.

## Vị trí code theo module

Entity/repository của mỗi bảng nằm trong module sở hữu được liệt kê ở ARCHITECTURE.md. Migration vẫn tập trung tại src/main/resources/db/migration, không tách datasource theo module. WalletBalanceRepository thuộc wallet/repository; ReportRepository và ActivityRepository thuộc report/repository, chỉ đọc các bảng cần thiết. Mọi lệnh ghi liên module do service điều phối giữ cùng một transaction.

## Transaction và khóa — đặc tả thuật toán

Mọi lệnh tiền chạy `@Transactional(isolation = READ_COMMITTED)`.
T05: D11 đã được người dùng xác nhận. Riêng tạo ví khóa users row **trước** insert idempotency (FK lấy shared lock trên user) để tránh deadlock nâng khóa; cả hai bước vẫn trong cùng transaction. Các bước còn lại và quy tắc rollback/replay giữ nguyên.
1. Lấy user từ principal và kiểm tra session.
2. Với thao tác tạo: insert idempotency placeholder trong cùng transaction, unique(user,key).
3. Xác định các wallet liên quan; SELECT FOR UPDATE theo walletId tăng dần.
4. Với goal, đọc walletId bất biến rồi khóa wallet trước goal. Với transaction edit, khóa transaction sau wallet và kiểm tra lại walletId/version.
5. Tính balance/allocation bằng SUM riêng; goal_entries JOIN savings_goals để xác định ví (quan hệ nhiều-một), COALESCE về 0. Không join đồng thời transactions và goal_entries rồi SUM gây nhân bản số tiền.
6. Validate owner, active, category, version và số liệu sau thay đổi.
7. Ghi nghiệp vụ và response idempotency trong cùng transaction.
8. Commit; lỗi thì rollback toàn bộ.

Trường hợp đọc transaction trước để biết ví nhưng ví đổi khi chờ: kiểm tra lại sau khóa, trả STALE_RESOURCE nếu khác; không cố khóa thêm theo thứ tự sai. Close wallet cũng phải khóa ví. Goal archive khóa goal; allocation khóa wallet rồi goal; không dùng đường gọi khóa ngược goal → wallet.

Tạo ví chưa có row để khóa: khóa users row trước khi kiểm tra giới hạn số ví/unique name và tạo ví. Goal creation khóa ví SAVINGS rồi tạo goal. Mỗi đường ghi phải ghi rõ tập row cần khóa trong method service điều phối.

Unique violation của idempotency: transaction bị lỗi phải rollback; sau đó ngoài transaction đó đọc bản ghi đã commit, so hash và trả replay/conflict. Không bắt exception rồi tiếp tục dùng transaction đã rollback-only. Nếu request gốc rollback thì request sau có thể thử lại. Placeholder chỉ tồn tại trong transaction chưa commit; response_status/response_body có thể null trong bước đó nhưng bắt buộc điền trước commit thành công.

Deadlock/lock timeout: rollback và trả 409 CONCURRENT_MODIFICATION; mobile có thể retry cùng key. Chưa tự retry vô hạn.

GET overview nhiều câu SUM: dùng read-only transaction REPEATABLE_READ cho cùng snapshot hoặc một truy vấn SQL nguyên tử. Chọn và kiểm thử tại T09. Không cộng từ nhiều request GET wallet riêng lẻ ở mobile.

## Kiểm thử DB bắt buộc

T07 đã kiểm chứng MySQL: transfer delta tổng0, không ghi income/expense, rollback sau insert/key, cạnh tranh transfers/expense/close và hai chiều A↔B. Transfer list/timeline đọc snapshot; UNION ALL chỉ một row/transfer, lọc cả hai đầu ví không nhân dòng, sort4keys với trùng timestamp/ID giữa bảng. Query kiểm owner của cả hai ví. Không thêm bảng activity, không ghi balance trùng. Xem T07_VERIFICATION.md; goal/overview/monthly vẫn task sau.

T06 đã kiểm chứng HTTP/MySQL: lock ví trước ledger, pointer recheck sau chờ, hai khoản chi cạnh tranh, update cùng version, đổi ví ngược chiều, close/delete expense và delete income/create expense cạnh tranh, rollback injected failure sau insert. Soft delete giữ row/deleted_at/version; các query số dư/list loại row đã xóa. SQL list JOIN nhiều-một lấy label, count/items trong REPEATABLE_READ, bind params/sort cố định. Xem T06_VERIFICATION.md; transfer/allocation writer tests thuộc task sau.

Testcontainers MySQL đúng version đề xuất; không thay bằng H2 cho lock, index, CHECK, migration, DECIMAL và integration tests. Có test hai request cùng chi tiền và test rollback giữa transfer.
