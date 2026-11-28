# Kiến trúc module theo chức năng

Checkpoint T10 bổ sung Groq (28/11/2026): đã thêm adapter **STT → LLM → bản nháp**, chọn `VOICE_PROVIDER=groq` và API key cục bộ để dùng; mặc định vẫn `stub`503. Giữ contract1.1.0/WAV PCM16 mono16kHz/30giây/10MiB. Test HTTP upstream giả đã PASS; **chưa gọi Groq Cloud thật/Android/staging**. Xem [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md) và STATE.md. Các checkpoint stub trước là lịch sử. Không làm T11.

Checkpoint hiện hành T10 (28/11/2026): **adapter + stub503 đã hoàn thành backend local; chưa tích hợp STT/NLP/LLM thật**. Người dùng chọn WAV PCM16 mono16kHz/30giây/10MiB. Contract1.1.0 giữ shape;30operation trước T10 và1voice stub. Verify199tests PASS. Xem [T10_VOICE.md](T10_VOICE.md), [T10_VERIFICATION.md](T10_VERIFICATION.md), STATE.md. Các checkpoint trước là lịch sử; dừng sau T10, không làm T11.

Checkpoint hiện hành T09 (28/11/2026): overview và báo cáo tháng/category đã triển khai backend local, contract1.1.0 giữ shape;30operation implemented/1voice planned. Verify176tests PASS. Xem [T09_REPORTS.md](T09_REPORTS.md), [T09_VERIFICATION.md](T09_VERIFICATION.md) và STATE.md. Các checkpoint cũ bên dưới là lịch sử; chưa Android/staging/dev flow. Dừng sau T09.

Lịch sử T08 restore (trước T09): contract1.1.0 bổ sung khôi phục goal theo yêu cầu28/11/2026; xem [T08_RESTORE.md](T08_RESTORE.md). Trạng thái hiện hành là checkpoint T09 ở đầu tài liệu.

T08 (27/11/2026): goal/entries đã triển khai backend local, tổng27 operation; overview/monthly T09 và voice T10 chưa triển khai. Xem [T08_SAVING.md](T08_SAVING.md), [T08_VERIFICATION.md](T08_VERIFICATION.md) và STATE.md. Giữ frozen v1.0.0, V1–V4 và dữ liệu dev; chưa Android/staging. Dừng sau T08. Các checkpoint trước bên dưới là lịch sử. Saving dùng GoalService facade → GoalWriteService READ_COMMITTED; GoalQueryService/GoalEntryService đọc REPEATABLE_READ. WalletAccessService.ownedMany lấy ví theo lô; repository liên module chỉ được đọc qua public service. GoalQueryRepository chỉ đọc SUM/paging, không ghi bảng wallet/transaction.

Cập nhật ngày 16/11/2026 theo lựa chọn của người dùng (D08). Một module là một package nghiệp vụ trong cùng ứng dụng Spring Boot; bên trong là controller, service, repository, dto, entity và enums khi cần. Một pom.xml, một database và một lần deploy; chưa phải Maven multi-module hoặc microservices.

## 1. Cấu trúc project

Checkpoint hiện hành T07 (27/11/2026): transfer có controller/DTO/service/repository, reuse entity/khóa ví/số dư/idempotency hiện có. report chỉ thêm ActivityController/ActivityService/ActivityRepository và DTO union/enums, không overview/monthly. TransferService facade →TransferWriteService giữ write transaction riêng; GET query services snapshot REPEATABLE_READ. Common.util.LedgerQuery chỉ parse HTTP page/date/wallet cho2 query routes, không service nghiệp vụ tiền. Xem [T07_TRANSFERS.md](T07_TRANSFERS.md); checkpoint T06 trở về trước bên dưới là lịch sử.

Checkpoint hiện hành T06 (26/11/2026): transaction có controller/DTO/service/repository và entity mutators. TransactionService facade gọi TransactionWriteService (transaction ghi) và TransactionQueryService (read snapshot); không tạo application/domain/infrastructure. Public services wallet/category kiểm quyền/khóa/số dư/category, repository chỉ inject trong module sở hữu. TransactionQueryRepository đọc transaction với JOIN wallets/categories để scope owner và lấy labels, không ghi dữ liệu module khác. Xem [T06_TRANSACTIONS.md](T06_TRANSACTIONS.md); checkpoint T05/T04 bên dưới giữ lịch sử.

Checkpoint T05 (19/11/2026): wallet/category đã có controller/service/repository/DTO, common.idempotency có reservation/replay nguyên tử. WalletCreationService giữ transaction tạo ví riêng để facade đọc replay sau rollback; gọi UserService.lockForWalletCreation, không inject UserRepository. WalletService giữ transaction rename/close và snapshot read; WalletAccessService/WalletBalanceService tách quyền/khóa/tính số dư. Xem [T05_WALLETS.md](T05_WALLETS.md). Các mô tả T03/T04 bên dưới là lịch sử từng giai đoạn, không phải trạng thái hiện hành.

Backend thực tế ở `backend_app/`. Cây dưới là kiến trúc đích. Sau T03 đã có main/common config/exception, common/entity, entity/enums trong module sở hữu và resources/db/migration V1–V4. Controller/service/repository/DTO nghiệp vụ vẫn chưa triển khai; không tạo thư mục hoặc repository rỗng.

T04 đã thêm controller/service/repository/DTO cho auth/user, common/security và cấu hình JWT/JSON. AuthService gọi UserService/AuthSessionService; UserProfileService phối hợp UserService với WalletSetupService chỉ đọc tồn tại ví. Không thêm wallet CRUD, repository tài chính hoặc controller task sau. AuthSessionService kiểm tra session cho security và không phụ thuộc ngược SecurityConfig; TokenService chỉ dùng encoder/properties/Clock.

~~~text
backend_app/
  pom.xml
  mvnw, mvnw.cmd, .mvn/wrapper/
  src/main/java/com/rinminh/backend_app/
    BackendAppApplication.java
    auth/
      controller/ service/ repository/ dto/request/ dto/response/ entity/
    user/
      controller/ service/ repository/ dto/request/ dto/response/ entity/
    wallet/
      controller/ service/ repository/ dto/request/ dto/response/ entity/ enums/
    category/
      controller/ service/ repository/ dto/response/ entity/ enums/
    transaction/
      controller/ service/ repository/ dto/request/ dto/response/ entity/ enums/
    transfer/
      controller/ service/ repository/ dto/request/ dto/response/ entity/
    saving/
      controller/ service/ repository/ dto/request/ dto/response/ entity/ enums/
    report/
      controller/ service/ repository/ dto/response/
    voice/
      controller/ service/ dto/request/ dto/response/ enums/ client/
    common/
      entity/  (mapped superclass timestamp/ID/version, không có bảng riêng)
      config/
      security/
      exception/
      util/
      idempotency/
        service/ repository/ entity/
  src/main/resources/
    application.properties
    db/migration/
  src/test/java/com/rinminh/backend_app/
    auth/ user/ wallet/ category/ transaction/ transfer/ saving/ report/ voice/
~~~

Các tên thư mục cùng dòng biểu thị thư mục riêng trong module, không phải tên package có dấu cách. Chỉ tạo thư mục khi có file thực tế; không tạo entity/repository rỗng cho voice hoặc report. Không tạo thêm các tầng application/domain/infrastructure, module identity/catalog/reporting/shared hoặc module finance lồng bên dưới base package.

## 2. Ví dụ hoàn chỉnh: module wallet

~~~text
wallet/
  controller/
    WalletController.java
  service/
    WalletService.java
    WalletAccessService.java
    WalletBalanceService.java
  repository/
    WalletRepository.java
    WalletBalanceRepository.java
  dto/
    request/
      CreateWalletRequest.java
      UpdateWalletRequest.java
      CloseWalletRequest.java
    response/
      WalletResponse.java
      WalletBalanceResponse.java
  entity/
    Wallet.java
  enums/
    WalletKind.java
~~~

- WalletService xử lý tạo, đổi tên, đóng ví.
- WalletAccessService tìm ví thuộc user, kiểm tra active và khóa các ví theo thứ tự ID.
- WalletBalanceService tính balance/allocated/available và kiểm tra đủ khả dụng.
- WalletBalanceRepository chỉ đọc các bảng cần thiết bằng SQL/projection để tính tổng. Nó không ghi giao dịch, goal entry hoặc transfer.

## 3. Trách nhiệm từng loại file

| Thư mục | Làm gì | Không làm gì |
|---|---|---|
| controller | Nhận HTTP, validate DTO, lấy principal, gọi service, trả DTO/status | Không query repository hoặc tính số dư |
| service | Xử lý nghiệp vụ, ownership, transaction, phối hợp các service cần thiết | Không phụ thuộc controller, không trả HTTP response trực tiếp |
| repository | Đọc/ghi DB, truy vấn khóa và tổng hợp | Không điều phối use case nhiều bước hoặc gọi API bên ngoài |
| dto/request | Hợp đồng input và Bean Validation | Không là JPA entity, không nhận balance/userId tùy ý |
| dto/response | Dữ liệu công khai cho mobile | Không lộ entity, passwordHash hoặc refresh hash |
| entity | Ánh xạ bảng bằng JPA, trạng thái/version | Không dùng làm request/response |
| enums | Giá trị cố định của module | Không tạo UNKNOWN trong ledger thu/chi |
| client | HTTP client cho STT/NLP/LLM trong voice | Không ghi dữ liệu tài chính |
| common | Cấu hình và hỗ trợ kỹ thuật dùng chung | Không chứa service nghiệp vụ tiền chung chung |

DTO dùng Java record khi phù hợp; map thủ công trong service hoặc thêm mapper/ trong chính module nếu mapping đủ lớn. Không bắt buộc Service interface + ServiceImpl; mặc định một concrete service. Interface dành cho dependency cần thay thế, ví dụ voice.client.VoiceParserClient và bản mock để test.

## 4. Module và dữ liệu sở hữu

| Module | Controller / service chính | Entity / bảng sở hữu |
|---|---|---|
| auth | AuthController, AuthService, AuthSessionService, TokenService | AuthSession, RefreshToken / auth_sessions, refresh_tokens |
| user | UserController, UserService | User / users |
| wallet | WalletController, WalletService, WalletAccessService, WalletBalanceService | Wallet / wallets |
| category | CategoryController, CategoryService | Category / categories |
| transaction | TransactionController, TransactionService | FinancialTransaction / transactions |
| transfer | TransferController, TransferService | Transfer / transfers |
| saving | GoalController, GoalEntryController, GoalService, GoalEntryService | SavingsGoal, GoalEntry / savings_goals, goal_entries |
| report | ReportController, ActivityController, ReportService, ActivityService | Không có entity nghiệp vụ mới; query/projection chỉ đọc |
| voice | VoiceController, VoiceService; client thay được | Không entity/repository vì không lưu bản nháp/âm thanh |
| common.idempotency | IdempotencyService | IdempotencyRequest / idempotency_requests |

Dùng tên FinancialTransaction để tránh nhầm entity giao dịch với transaction của Spring. Bảng vẫn tên transactions; không đổi contract hoặc tên JSON vì đổi tên class.

AuthService gọi UserService để đăng ký/tìm thông tin xác thực; auth không tự tạo UserRepository riêng. Dữ liệu password hash chỉ dùng nội bộ, không đưa vào UserResponse. UserService không gọi ngược AuthService.

## 5. Luồng xử lý thông thường

~~~text
React Native
  → TransactionController
  → TransactionService
  → TransactionRepository
  → MySQL
~~~

TransactionService gọi CategoryService để kiểm tra danh mục, WalletAccessService để xác minh/khóa ví và WalletBalanceService để kiểm tra số dư. Sau ghi, service map entity thành response DTO.

Các module gọi service công khai của nhau. Không gọi controller hoặc tự ghi vào bảng do module khác sở hữu. Repository chỉ được inject vào service của module sở hữu.

Ngoại lệ đọc có chủ đích:
- transfer.repository.TransferQueryRepository JOIN hai ví để scope owner hai đầu, trả transfer history; không ghi wallet. report.repository.ActivityRepository UNION ALL ledger bằng DTO và không inject repository module khác.
- transaction.repository.TransactionQueryRepository lấy transaction DTO bằng owner-scoped JOIN wallets/categories, query count/page không N+1; không ghi vào hai bảng đó. TransactionRepository đọc scalar walletId theo owner để biết tập ví cần khóa.
- wallet.repository.WalletBalanceRepository đọc các bảng tiền bằng SQL tổng hợp.
- report.repository.ReportRepository và ActivityRepository đọc các bảng cần thiết để làm báo cáo/timeline.
Các repository này trả projection/DTO nội bộ, không ghi dữ liệu và không import repository của module khác. Khóa ngoại DB giữ nguyên. Quan hệ entity liên module chỉ khi cần mapping; ưu tiên scalar ID để tránh lazy serialization và cascade write ngoài ý muốn.

## 6. Nghiệp vụ liên quan nhiều module

Một public method của service điều phối có @Transactional chịu trách nhiệm toàn bộ lệnh. Các service bên dưới tham gia cùng transaction (REQUIRED), không dùng REQUIRES_NEW cho từng bước tài chính.

Ví dụ TransferService.createTransfer:
1. Xác minh principal và Idempotency-Key theo DATABASE.md.
2. Gọi WalletAccessService khóa hai ví theo ID tăng dần, kiểm tra cùng owner và active.
3. Gọi WalletBalanceService lấy số dư sau khi đã khóa, kiểm tra nguồn đủ khả dụng.
4. Lưu một Transfer qua TransferRepository. Không tạo hai giao dịch thu/chi.
5. Lưu kết quả idempotency và commit cùng một transaction.

Balance được tính từ dữ liệu nguồn nên không có hai lệnh cập nhật balance thủ công. Nếu lỗi thì rollback cả transfer và idempotency. Ranh giới package khác nhau không ngăn transaction nguyên tử vì các module dùng cùng datasource/transaction manager.

GoalEntryService tương tự: đọc walletId bất biến của goal → khóa ví → khóa goal → kiểm tra khả dụng/net goal → ghi entry. Chi tiết thứ tự khóa và retry nằm ở DATABASE.md.

## 7. Tránh phụ thuộc vòng

- auth → user; không user → auth.
- transaction → wallet, category; không wallet → TransactionService.
- transfer → wallet; không wallet → TransferService.
- saving → wallet; không wallet → GoalEntryService.
- voice → wallet/category để đọc; không voice → service ghi tiền.
- report → query repository chỉ đọc và WalletBalanceService khi cần.
- user phục vụ GET /me có thể dùng UserProfileService riêng để phối hợp UserService và WalletService; UserService lõi không gọi wallet, tránh vòng khi wallet cần khóa user lúc tạo ví.

WalletBalanceService không gọi TransactionService/GoalService/TransferService để cộng tiền; dùng WalletBalanceRepository chỉ đọc. common.security chứa principal và tích hợp Spring Security; phần kiểm tra phiên gọi AuthSessionService, nhưng UserService/AuthSessionService không phụ thuộc ngược lớp cấu hình security.

common.idempotency là hỗ trợ kỹ thuật, không quyết định đủ tiền hay tạo nghiệp vụ. Idempotency row và dữ liệu nghiệp vụ phải dùng cùng transaction; xử lý unique conflict sau rollback theo DATABASE.md.

## 8. Quy ước để đọc và mở rộng

- Controller mỏng; service quá lớn thì tách theo nhiệm vụ trong service/ của module, ví dụ TransactionQueryService, không tự thêm tầng mới.
- Method tên rõ: createTransaction, transferMoney, allocateToGoal.
- Test theo cấu trúc module: wallet/service/WalletServiceTest, transfer/service/TransferServiceIT.
- common.util chỉ dành hàm nhỏ thuần túy; không tạo MoneyManager hoặc GenericService ôm mọi nghiệp vụ.
- Không gọi HTTP provider khi đang giữ khóa/transaction tài chính.
- Pagination và index trước; chỉ cache/tách service khi có số liệu chứng minh nhu cầu.
- Cấu trúc mới không đổi endpoint, schema, dependency trong pom hoặc quy tắc tiền.
