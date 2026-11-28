# Sổ quyết định

## D28 CONFIRMED — bàn giao source qua GitHub và chạy local

Người dùng chưa muốn chi phí hosting, yêu cầu hỗ trợ đưa repo lên GitHub và cung cấp đích https://github.com/nguyenminh237/DACN2. Chuẩn bị/push source và tài liệu đã rà; mỗi thành viên clone và tạo cấu hình/database local riêng, voice có thể dùngstub. Không đưa.env/password/JWTsigningsecret/Groqkey/credentialdemo/buildcache hoặc ZIP ứng dụng cũ vàoGit. Đây không phải xác nhận bỏ tiêu chí URL/Android củaT11 hoặc tự đổi engine/schema/API; không tự tạo ReactNative app.

Trạng thái: CONFIRMED = người dùng xác nhận; PROPOSED = lựa chọn kỹ thuật được nêu công khai; OPEN = phải có câu trả lời trước khi triển khai phần phụ thuộc; SUPERSEDED = đã thay thế.

| ID | Trạng thái | Quyết định / câu hỏi | Tác động |
|---|---|---|---|
| D01 | CONFIRMED | Spring Boot 3.2.3, Maven/pom.xml | Không tự nâng version |
| D02 | CONFIRMED | Java 21, MySQL qua Docker | Toolchain backend |
| D03 | CONFIRMED | Nhiều ví; tổng số dư = tổng số dư các ví | Mọi giao dịch phải có walletId |
| D04 | CONFIRMED | Không cho khả dụng âm | Kiểm tra mọi thao tác tiền |
| D05 | CONFIRMED | Access + refresh token; thu hồi phiên khi logout | Bảng phiên, rotation, mobile refresh |
| D06 | CONFIRMED | Ví tiết kiệm riêng; mỗi mục tiêu gắn đúng một ví; phân bổ trong ví đó; không âm khả dụng từng ví | Người dùng xác nhận ngày 15/11/2026 |
| D07 | CONFIRMED | Có chuyển tiền nội bộ, chỉ chuyển tiền khả dụng, không phí | Người dùng xác nhận ngày 15/11/2026 |
| D08 | CONFIRMED | Module theo chức năng; bên trong controller/service/repository/dto/entity/enums; common dùng chung; một pom.xml | Người dùng yêu cầu cập nhật ngày 16/11/2026; thay cấu trúc application/domain/infrastructure và module finance gộp trước đây |
| D09 | PROPOSED | MySQL 8.0.36 cho môi trường tái lập với stack đã pin; Java 21 | Testcontainers dùng cùng image; không tự đổi lên latest |
| D10 | PROPOSED | springdoc 2.5.0; dependency khác theo Boot BOM | Tương thích nhánh Boot 3.2.x |
| D11 | CONFIRMED | READ_COMMITTED; tạo ví khóa user; đổi tên/đóng khóa ví trước kiểm tra; version chống ghi đè | Người dùng xác nhận khi chuẩn bị T05; xem checkpoint 19/11/2026 bên dưới |
| D12 | CONFIRMED | Access 15 phút; refresh/phiên tối đa 7 ngày từ login, không gia hạn khi rotate; JWT skew30 giây; logout vô hiệu phiên ngay | Người dùng xác nhận tại T04 ngày 18/11/2026; configurable, kiểm thử bằng Clock |
| D13 | CONFIRMED | Số dư ban đầu chỉ nhập khi tạo ví; ví đóng vẫn giữ lịch sử, không hard-delete | Không làm sai báo cáo |
| D14 | PROPOSED | Không thêm phí chuyển, giao dịch lặp, nhiều tiền tệ, quên mật khẩu/email verification trong MVP | Không được UI/AI tự mở rộng |
| D15 | OPEN | Deadline và địa chỉ backend staging | Không chặn thiết kế; chặn việc xác nhận bàn giao chạy thật |
| D16 | CONFIRMED | UNKNOWN chỉ trong bản nháp AI; chọn INCOME/EXPENSE/TRANSFER trước ghi sổ | Không lưu hoạt động UNKNOWN vào ledger, không có bảng draft trong MVP |
| OLD01 | SUPERSEDED | Một ví duy nhất | Thay bằng D03 ngày 15/11/2026 |
| OLD02 | SUPERSEDED | Hết access token thì luôn đăng nhập lại | Thay bằng D05 ngày 15/11/2026 |

## Làm rõ D06 ngày 15/11/2026

Người dùng chọn mỗi mục tiêu gắn một ví tiết kiệm và phân bổ tiền trong ví đó. Phương án trước đây một goal nhận tiền từ nhiều ví đã bị thay thế. Nạp ví tiết kiệm bằng TRANSFER; ALLOCATE/RELEASE là nghiệp vụ riêng, không thay đổi tổng tiền và không phải thu/chi.

Chi tiết triển khai công khai: wallets.kind = REGULAR hoặc SAVINGS; một ví SAVINGS có nhiều mục tiêu, một mục tiêu có walletId bất biến. Có thể tạo nhiều ví SAVINGS; không tự gộp số dư các ví để xét đủ tiền. Giao dịch thu/chi được phép ở cả hai loại ví nhưng chỉ chi phần khả dụng. Muốn mua bằng tiền đã phân bổ: RELEASE rồi EXPENSE, hoặc RELEASE → TRANSFER → EXPENSE.

## Thay đổi kiến trúc ngày 16/11/2026

Làm rõ D06 cùng ngày: “TK tiết kiệm” là nhãn ví; người dùng chủ động phân bổ tiền trong ví cho mục tiêu. currentAmount / targetAmount là tiền đang phân bổ / số tiền đích. Ví 1.000.000, khẩn cấp 200.000/500.000 và laptop 400.000/20.000.000 còn 400.000 chưa phân bổ. Không tự chia tiền, không cộng mục tiêu thêm vào tài sản; tổng target không bị giới hạn bởi số dư. Đây là diễn giải cụ thể của D06, không thêm loại giao dịch chuyển tiền giữa mục tiêu.

Module hiện hành: auth, user, wallet, category, transaction, transfer, saving, report, voice. Các nghiệp vụ liên module vẫn dùng một transaction do service điều phối quản lý. Không thay database hoặc API; chỉ đổi cách tổ chức code/tài liệu. Các module không lưu DB như voice không tạo entity/repository cho đủ hình thức.

## T01 — 16/11/2026

- D17 CONFIRMED: người dùng xác nhận `backend_app/` là backend thực tế; `backend/` chỉ là dự kiến. Hoàn thiện code có sẵn, không tạo lại ứng dụng.
- Giữ package `com.rinminh.backend_app`, main `BackendAppApplication`, artifact `identity-service`, Wrapper Maven 3.9.16: lựa chọn kỹ thuật tiếp nối ứng dụng hiện có, không đổi nghiệp vụ/API.
- Áp dụng đề xuất D09 cho T01: dev/test cùng MySQL 8.0.36, port host 3307. Không tự đổi D09 thành xác nhận của người dùng.
- Giữ application.properties. JWT/resource-server thuộc T04, springdoc thuộc T02, migration nghiệp vụ thuộc T03. Không sinh module rỗng; fallback common/exception chưa phải contract lỗi nghiệp vụ được freeze.

## T01 — 16/11/2026

- D17 CONFIRMED: người dùng xác nhận `backend_app/` là backend thực tế; `backend/` chỉ là dự kiến. Hoàn thiện code có sẵn, không tạo lại ứng dụng.
- Giữ package `com.rinminh.backend_app`, main `BackendAppApplication`, artifact `identity-service`, Wrapper Maven 3.9.16: lựa chọn kỹ thuật tiếp nối ứng dụng hiện có, không đổi nghiệp vụ/API.
- Áp dụng đề xuất D09 cho T01: dev/test cùng MySQL 8.0.36, port host 3307. Không tự đổi D09 thành xác nhận của người dùng.
- Giữ application.properties. JWT/resource-server thuộc T04, springdoc thuộc T02, migration nghiệp vụ thuộc T03. Không sinh module rỗng; fallback common/exception chưa phải contract lỗi nghiệp vụ được freeze.

## T02 — lịch sử chuẩn bị ứng viên (18/11/2026)

- D18 CONFIRMED: người dùng chọn giữ **X-Trace-Id** theo code T01; thay tên X-Request-Id trong dự thảo. Error.traceId/log dùng cùng giá trị server sinh.
- D19 CONFIRMED (quy trình): người dùng sẽ đại diện nhóm xác nhận **sau khi xem kết quả**. Điều này chưa phải xác nhận freeze. Contract hiện 1.0.0-rc.1, REVIEW_PENDING.
- OpenAPI tĩnh tại contracts/openapi.json là nguồn schema, sinh types bằng openapi-typescript; chưa thêm springdoc vì chưa có controller nghiệp vụ. Đây là cách triển khai T02 trong phạm vi được yêu cầu, không đổi HTTP API đang chạy hoặc tự xác nhận D10.
- D13 và transfer append-only vẫn PROPOSED; thứ tự transfer list đề xuất occurredOn DESC,id DESC để review. Không triển khai phần dữ liệu phụ thuộc trước xác nhận. Exact audio MIME/duration để OPEN T10; không quảng cáo nhận mọi định dạng.
- Làm rõ từ BUSINESS_RULES/API_CONTRACT: note tùy chọn hoặc null khi create, bắt buộc nullable khi PATCH transaction, response luôn có note. Input money tối đa 15 chữ số; response DECIMAL(19,0) có thể tới 19; net có thể âm. Request không nhận owner hoặc field tính toán.
- Không đổi schema DB, không tạo module nghiệp vụ. Xem T02_REVIEW.md trước khi ghi freeze/DONE.

## T02 — xác nhận freeze v1 (18/11/2026)

- D20 CONFIRMED: sau khi xem kết quả, người dùng đại diện nhóm chọn trực tiếp “Xác nhận bản review, freeze thành v1.0.0”. Contract v1.0.0 frozen; T02 DONE. Thay thế trạng thái chờ xác nhận ở phần chuẩn bị ứng viên phía trên.
- D13 chuyển CONFIRMED: openingBalance chỉ nhập khi tạo; kind bất biến; đóng ví khi balance=allocated=0, giữ lịch sử, không hard-delete.
- D21 CONFIRMED: transfer chỉ create/list (append-only); điều chỉnh bằng transfer ngược; thứ tự list occurredOn DESC,id DESC. Không sửa/xóa transfer trong MVP.
- X-Trace-Id giữ theo D18; note optional/null khi create, required nullable khi PATCH transaction, có trong response. Không đổi shape đã review.
- MIME/duration audio vẫn OPEN ở T10 theo chính nội dung người dùng đã xác nhận; không tự chốt D09/D10/D11/D12 hoặc giới hạn ví/goals. Không đổi schema DB, không triển khai T03.

## T03 — ghi nhận triển khai schema/mapping (18/11/2026)

Người dùng yêu cầu chỉ hoàn thành T03 rồi dừng. V1–V4 triển khai data dictionary trong DATABASE.md và contract đã freeze, không đổi endpoint/payload/API version. Không tự chọn lại D11 (thuật toán khóa) hoặc D12 (TTL); đây chưa phải phần service nghiệp vụ.

Các lựa chọn kỹ thuật để mapping khớp schema: scalar IDs liên module và FK RESTRICT; enum STRING với JDBC VARCHAR; JSON response idempotency bằng Map/JSON type; timestamp kỹ thuật do DB sinh và ánh xạ Instant/UTC. common/entity chỉ chứa metadata, không có service tiền dùng chung.

Tên/email dùng utf8mb4_0900_as_ci để unique không phân biệt hoa thường và vẫn phân biệt dấu tiếng Việt; code/enum/hash/UUID dùng ascii_bin. CategoryType nằm trong category, TransactionType nằm trong transaction để tránh phụ thuộc ngược module. Không tạo repository rỗng; thêm khi service thực sự dùng.

Idempotency response_status/body cùng nullable cho placeholder đúng thiết kế; CHECK chỉ nhận cặp NULL hoặc 2xx+JSON. Service T05 phải hoàn tất response trước commit. Storage money DECIMAL19 và JPA @Digits không thay thế giới hạn input15 của contract. Sau khi migration đã áp, mọi sửa schema phải dùng migration mới.

## T04 — xác thực và mặc định đã xác nhận (18/11/2026)

- D22 CONFIRMED: người dùng trả lời “Xác nhận các mặc định trên” cho D12, BCrypt cost12, login5 failures/phút/IP+email và refresh30/phút/session. Các giá trị là mặc định cấu hình, không đóng đinh trong schema response.
- Triển khai 5 operation auth/profile theo frozen v1.0.0, không đổi shape/status/security contract, không sửa V1–V4. Metadata chỉ đánh dấu implemented-t04; các endpoint tài chính vẫn planned/deny. Chưa làm T05.
- AuthService facade không transaction; UserService và AuthSessionService giữ transaction thuộc module. Refresh projection tìm identity rồi khóa session trước token, READ_COMMITTED; reuse trả kết quả lỗi để COMMIT revoke, facade ném 401 sau commit. Đây là lựa chọn kỹ thuật cho auth, không tự xác nhận D11 tài chính.
- Limiter trong bộ nhớ một JVM, fixed window60 giây và Clock, lấy remoteAddr (không tin forwarded headers). Dự trữ lượt login trước BCrypt; success reset bucket. Đăng ký mặc định5/phút/IP, unknown-refresh30/phút/IP, max10000 bucket và fail closed khi đầy là cấu hình triển khai bổ sung; không phải thay shape API hoặc triển khai hạ tầng mới. Multi-replica/proxy để đánh giá sau.
- /me đọc trạng thái có ví qua WalletSetupService tối thiểu; không tạo/list/sửa ví và không inject repository wallet vào user/auth. JSON strict và ApiError dùng chung MVC/security; MVC INFO tránh diagnostic rejected credentials.
- Secret JWT không có mặc định production. Helper chỉ tạo key local nếu thiếu/placeholder, giữ key hợp lệ; tests dùng key riêng/cost4, không thay defaults production. Không chạy app T04 trên volume dev trong phiên này.

## Hỗ trợ Swagger theo yêu cầu người dùng (18/11/2026)

Người dùng yêu cầu test bằng Swagger. Áp dụng lựa chọn kỹ thuật springdoc2.5.0 đã nêu ở D10 cho Boot3.2.3, không nâng Boot/Java. UI tải file contract v1.0.0 tĩnh đóng gói từ documents bằng Maven; không thay spec frozen bằng kết quả suy ra từ controller. Chỉ public GET tài liệu/assets/config; API auth/financial authorization giữ nguyên. Không triển khai T05. Đây là ghi nhận lựa chọn triển khai, không tự đổi D10 thành CONFIRMED version do người dùng chọn.

## T05 — xác nhận khóa và triển khai ví (19/11/2026)

- Người dùng đã trả lời “Xác nhận phương án khóa và transaction trên” cho READ_COMMITTED, khóa user khi tạo ví, khóa ví khi đổi tên/đóng và version chống ghi đè. D11 chuyển CONFIRMED. Không cần hỏi lại lựa chọn đã được xác nhận trong phiên trước khi compact.
- Tạo ví khóa user trước insert idempotency có FK tới user để tránh nâng shared lock lên exclusive giữa các request đồng thời. Idempotency và ví cùng một transaction; unique collision rollback xong mới đọc replay. Rename/close khóa ví theo owner, kiểm version trước flush. MySQL HTTP/concurrency/rollback tests PASS tại T05_VERIFICATION.md.
- Giữ v1.0.0 frozen, không sửa migration. Sáu operation T05 được triển khai; không triển khai API T06 trở đi. Số dư đọc từ ledger hiện có bằng SUM riêng, GET list/detail dùng REPEATABLE_READ snapshot.
- Giới hạn 50 ví vẫn là đề xuất, không áp. Tên unique kể cả ví đóng theo schema hiện có; trùng tên trả409 CONCURRENT_MODIFICATION cùng thông báo an toàn, không thêm mã lỗi mới. Close lại với version hiện tại là no-op200; version cũ409. Rename vẫn chỉ đổi tên/version, không có API mở lại hoặc đổi kind/openingBalance.
- D15 staging/deadline và audio T10 vẫn OPEN; chưa coi MySQL container test là Android/staging/dev-volume đã chạy.

## T06 — triển khai thu/chi theo contract đã chốt (26/11/2026)

- Người dùng yêu cầu chỉ T06, đối chiếu source và dừng sau task. D11/D20 đã xác nhận là nền tảng: READ_COMMITTED, wallet locks, version và frozen v1.0.0. Không có quyết định nghiệp vụ/API mới cần hỏi; không tự đánh dấu các đề xuất khác thành CONFIRMED.
- TransactionService facade đứng ngoài transaction tạo để đọc replay sau rollback unique conflict. TransactionWriteService giữ một transaction cho reserve/wallet lock/validate/ledger/response. Update/delete đọc pointer scalar thuộc owner, khóa ví tăng dần rồi khóa transaction, kiểm lại walletId/version sau chờ. Không giữ entity stale từ lần đọc pointer, không khóa bổ sung ví theo thứ tự ngược.
- WalletBalanceService kiểm delta cuối của mỗi ví, kể cả allocated hiện có. Xóa/giảm/move khoản thu phải còn đủ khả dụng; overflow409 CONCURRENT_MODIFICATION. Ví đóng409 CONCURRENT_MODIFICATION với thông báo an toàn, không thêm WALLET_CLOSED sau freeze. Ngày trước1900 là400 INVALID_REQUEST, malformed400 INVALID_DATE_FORMAT, tương lai422 FUTURE_TRANSACTION_DATE. Mã lỗi đều thuộc catalog v1.
- PATCH đủ form/note nullable, source bất biến; DELETE query version/no body/xóa mềm, lần hai404. Category history vẫn đọc nếu inactive; ghi mới/sửa phải dùng category active phù hợp. GET dùng owner-scoped joins lấy labels, snapshot REPEATABLE_READ cho count/items, sort cố định.
- Không đổi schema/pom/stack/contract shapes. T06 verify PASS97 tests, runtime schema239 T06 +128 wallet +113 auth. Backend local đã hoàn tất; Android nhập tay end-to-end còn chưa chạy và được ghi rõ, không coi là đã bàn giao mobile/staging.

## Hỗ trợ local/Swagger — 27/11/2026

Người dùng yêu cầu sửa lỗi khởi động và hướng dẫn test. Log xác định8080 đang bị dùng, DB/Flyway đã validate thành công. Chọn sửa helper local: preflight TCP, tham số -Port và forward server.port qua Maven; không tự kill process hoặc đổi port mặc định trong application.properties. Đây là lựa chọn triển khai helper trong phạm vi yêu cầu, không quyết định nghiệp vụ/API hoặc xác nhận đề xuất còn OPEN. Năm kiểm tra script fixture PASS, chưa khởi động app thật/ghi DBdev ở lượt hỗ trợ. Hướng dẫn đủ17 operation T01–T06 tại SWAGGER_TEST.md; không triển khai T07.

## T07 — transfer/activity theo D07/D11/D21 (27/11/2026)

- Người dùng chỉ yêu cầu T07. Chuyển ví không phí/chỉ available và append-only/sort đã CONFIRMED tại D07/D21; thuật toán khóa theo D11/DATABASE. Không có lựa chọn nghiệp vụ/API mới cần chốt; không tự xác nhận giới hạn ví/goal hoặc các đề xuất còn OPEN.
- TransferService facade giữ unique-conflict replay sau rollback. TransferWriteService READ_COMMITTED reserve→khóa hai ví cùng owner/active theo ID tăng→kiểm delta cuối→insert một transfer→complete response→commit. Không ghi hai income/expense hoặc cập nhật balance trùng. Both-owner query predicates bảo vệ list/activity cả khi có SQL fixture sai owner.
- Report module chỉ có activity read model T07: UNION ALL live transactions và transfers, mỗi transfer một item, không goal entries; snapshot REPEATABLE_READ count/items. Sort đúng occurredOn DESC,createdAt DESC,kind ASC,recordId DESC, giữ numeric ID và phân biệt kind khi ID hai bảng trùng. DTO sealed bảo vệ kind/record, không bảng mới.
- Dùng mã lỗi v1 sẵn có: cùng ví400 INVALID_REQUEST, ví đóng/overflow409 CONCURRENT_MODIFICATION, thiếu available409 INSUFFICIENT_AVAILABLE_BALANCE, future date422 FUTURE_TRANSACTION_DATE. Không thêm endpoint transfer detail/PATCH/DELETE hoặc shape/migration/version mới.
- Verify PASS122 tests gồm TransferActivityIT25; runtime254 T07 samples cùng hồi quy T04–T06 PASS. Không chạy ghi dữ liệu dev/Android/staging; không triển khai T08/T09.

## Cách cập nhật

Ghi ngày, câu trả lời của người dùng, tác động tới schema/API/test. Không chỉ đổi một ô trạng thái. Khi đổi quyết định đã bàn giao, tăng phiên bản contract và ghi API_CHANGELOG.md.

## T08 — triển khai saving theo D06/D11/frozen v1 (27/11/2026)

Người dùng yêu cầu chỉ T08. Không có xác nhận nghiệp vụ mới, không đổi trạng thái đề xuất100goals/50ví hoặc D15/audio. Create goal và entries có reservation/data/snapshot cùng transaction; collision rollback trước replay. PATCH/archive/entry khóa wallet trước goal; query snapshot RR và batch wallet/goal sums. Version thuộc metadata, không tăng bởi entry append-only; metadata/status được đọc mới. Archive net0 cho phép trên ví đã đóng, repeated current-version no-op; goal archive chặn PATCH/entry mới, giữ lịch sử/replay. Dùng lỗi v1 hiện có (T08_SAVING.md), không thêm enum/code/schema hoặc migration. Test và giới hạn tại T08_VERIFICATION.md; dừng trước T09.

## D23 CONFIRMED — khôi phục goal (28/11/2026)

Người dùng chọn trực tiếp “hợp lí, hãy bổ sung cho tôi nào” sau đề xuất khôi phục goal giữ ID/lịch sử, không tự phân bổ tiền. Bổ sung POST /goals/{id}/restore, version bắt buộc, JWT/owner và ví SAVINGS còn hoạt động. Khóa wallet trước goal, clear archivedAt, version tăng khi đổi; active/current-version no-op. Giữ deadline quá hạn để status OVERDUE, không tạo goal/entries mới. Contract1.1.0 bổ sung tương thích, lưu nguyên bản1.0.0 trong contracts/releases/openapi-1.0.0.json; không migration hoặc T09. Các chi tiết khóa/version/no-op/closed-wallet là lựa chọn triển khai theo quy tắc writer T08 hiện có; không phải xác nhận mới về giới hạn hoặc audio.

## D24 CONFIRMED — recent của overview (28/11/2026)

Người dùng chọn “5 giao dịch mới nhất toàn bộ lịch sử” cho recentTransactions thay vì chỉ tháng chọn. Chỉ live INCOME/EXPENSE, sort occurredOn DESC,id DESC, tối đa5; monthSummary theo month còn số dư hiện tại. Giữ contract1.1.0, chỉ làm rõ description. T09 chọn read-only REPEATABLE_READ ngoài cùng, tái dùng public WalletService và TransactionQueryService.recent; không N+1 labels. Closed history giữ, monthly filterowner404; percentages HALF_UP2/amount DESC,categoryCode ASC là lựa chọn triển khai theo contract. Query/index review giữ schema/index hiện có, không tự xác nhận SLA/giới hạn/user staging.

## D25 CONFIRMED — phạm vi T10 stub/adapter (28/11/2026)

Người dùng chọn trực tiếp “Adapter + stub503, provider giả chỉ trong test”. Triển khai boundary VoiceParserClient, endpoint multipart/draft policy/timeout và mock-provider tests; defaultUnavailable trả503, không giảAI/READY hoặc bật mock trong app thường. Tích hợp STT/NLP/LLM thật để riêng khi user yêu cầu; không tự làm T11.

## D26 CONFIRMED — định dạng voice đầu tiên (28/11/2026)

Người dùng chọn WAV PCMmono16kHz tối đa30giây/10MiB theo câu hỏi có16-bit. Chốt RIFF/WAVE PCM16little-endian format-tag1/mono/16000Hz, MIMEaudio/wav/audio/x-wav/audio/wave; validate chunk/header/data duration, request11MiB như contract. Trước đây OPEN về MIME/duration đã được giải quyết cho subset này; không tự hứaMP3/M4A/allcodec hoặc recorder mobile chưa kiểm chứng. Không đổi shape1.1.0; chỉ descriptions/status/deferred metadata. Hintclosed400 thay vì409 chưa có trong frozenvoice; bounded executor2/timeout10000ms và Tomcatdrain12MiB là chi tiết kỹ thuật triển khai, không nới acceptance10/11MiB.

## D27 CONFIRMED — tích hợp Groq sau stub T10 (28/11/2026)

Người dùng yêu cầu trực tiếp “hãy thực hiện dùng Groq STT → Groq LLM → bản nháp, để frontend có luồng ghi âm chạy thật”. Mở rộng phạm vi D25, giữ stub làm mặc định khi chưa cấu hình, thêm lựa chọn groq; mock provider vẫn chỉ trong test. Không đổi D26/audio hoặc public contract1.1.0, không tự làm T11. Chọn whisper-large-v3 + openai/gpt-oss-20b strict JSON schema, HTTP timeout mỗi bước12s/deadline chung30s, fixedHTTPS/khôngretry/responsecap là lựa chọn triển khai, models/limits đổi được bằng env. Thiếu/placeholderkey khi chọngroq làm startupfail khôngecho; .env không bị đọc/sửa trong phiên này. Người dùng tự cấu hình key trong backend, không đưa sang frontend. Chưa gọi Groq thật hoặc đo độ chính xác; xem T10_GROQ.md/T10_GROQ_VERIFICATION.md.

## T11 — phạm vi kiểm chứng ngày28/11/2026

Người dùng yêu cầu tiếp tục riêng T11; chưa chọn server/nền tảng khi được hỏi deploy, xác nhận chưa có Android sẵn. D15 giữ OPEN; không coi lời hỏi là phê duyệt môi trường hoặc miễn tiêu chí URL/Android. Tiếp tục phần độc lập: regressionsecurity/concurrency, demoDockerlocal tách dev, requestcollection và checklist. T11 IN_PROGRESS cho đến khi có bằng chứng các tiêu chí còn thiếu hoặc người dùng chốt lại scope. Sửa doublecountregistration khôi phục đúng cấu hình5request/phút, không đổi ngưỡng/API/schema. JRE21/nonroot/read-only/loopback8082/volume demo riêng và PythonseedquaAPI là lựa chọn triển khai để kết quả review được; không yêu cầu chuyển cách dev hiện có.

## D28 CONFIRMED — chia sẻ source GitHub để frontend chạy local

Người dùng chưa muốn tốn phíhosting, yêu cầu hỗ trợ push và cung cấp repo https://github.com/nguyenminh237/DACN2. Đã chuẩn bị/push source và hướng dẫn mỗi máy tựtạo.env/MySQL/accountlocal; chưa cần server trảphí để frontend bắtđầu. Repođích hiệnpublic, được thôngbáo trướcpush; không tự đổi visibility. Khôngđưasecret/databasevolume/credentialdemo/buildcache/ZIPcũ lênrepo. Không tựcoi GitHub làAPIdeploy hoặc miễn nghiệmthuAndroid/T11; D15 giữOPEN. SourceGitđược khởi tạo đúngbackend_app/basepackage hiện có, không tạo mobileApp hoặc thaycontract.
