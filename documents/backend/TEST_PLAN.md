# Kế hoạch kiểm thử

Checkpoint T11 hiện hành28/11/2026:215tests PASS/63demoHTTPsamples đủ31operation; có P0matrix tại [T11_VERIFICATION.md](T11_VERIFICATION.md). Chưa Android/staging/GroqCloud thật; T11IN_PROGRESS. Các checkpoint T10 trở về trước bên dưới là lịch sử.

Checkpoint T11 — 28/11/2026: **backend local và demo Docker PASS; T11 IN_PROGRESS**, chưa URLstaging/Android. Fullverify215tests không lỗi/skip; demo63HTTPresponses phủ31operations khớp contract1.1.0. Sửa doublecount rate limit đăng ký, thêm regression; chuẩn bị Postman31request và demo2user riêng. Xem [T11_HANDOFF.md](T11_HANDOFF.md), [T11_VERIFICATION.md](T11_VERIFICATION.md) và STATE.md. Người dùng chưa chọn server và xác nhận chưa có Android sẵn; D15 cònOPEN. Các checkpoint trước là lịch sử.

Checkpoint T10 bổ sung Groq (28/11/2026): đã thêm adapter **STT → LLM → bản nháp**, chọn `VOICE_PROVIDER=groq` và API key cục bộ để dùng; mặc định vẫn `stub`503. Giữ contract1.1.0/WAV PCM16 mono16kHz/30giây/10MiB. Test HTTP upstream giả đã PASS; **chưa gọi Groq Cloud thật/Android/staging**. Xem [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md) và STATE.md. Các checkpoint stub trước là lịch sử. Không làm T11.

Checkpoint hiện hành T10 (28/11/2026): **adapter + stub503 đã hoàn thành backend local; chưa tích hợp STT/NLP/LLM thật**. Người dùng chọn WAV PCM16 mono16kHz/30giây/10MiB. Contract1.1.0 giữ shape;30operation trước T10 và1voice stub. Verify199tests PASS. Xem [T10_VOICE.md](T10_VOICE.md), [T10_VERIFICATION.md](T10_VERIFICATION.md), STATE.md. Các checkpoint trước là lịch sử; dừng sau T10, không làm T11.

Checkpoint hiện hành T09 (28/11/2026): overview và báo cáo tháng/category đã triển khai backend local, contract1.1.0 giữ shape;30operation implemented/1voice planned. Verify176tests PASS. Xem [T09_REPORTS.md](T09_REPORTS.md), [T09_VERIFICATION.md](T09_VERIFICATION.md) và STATE.md. Các checkpoint cũ bên dưới là lịch sử; chưa Android/staging/dev flow. Dừng sau T09.

Lịch sử T08 restore (trước T09): contract1.1.0 bổ sung khôi phục goal theo yêu cầu28/11/2026; xem [T08_RESTORE.md](T08_RESTORE.md). Trạng thái hiện hành là checkpoint T09 ở đầu tài liệu.

T08 (27/11/2026): goal/entries đã triển khai backend local, tổng27 operation; overview/monthly T09 và voice T10 chưa triển khai. Xem [T08_SAVING.md](T08_SAVING.md), [T08_VERIFICATION.md](T08_VERIFICATION.md) và STATE.md. Giữ frozen v1.0.0, V1–V4 và dữ liệu dev; chưa Android/staging. Dừng sau T08. Các checkpoint trước bên dưới là lịch sử.

Không viết test chỉ lặp implementation. Mỗi test phải bảo vệ một hành vi hoặc rủi ro có thể quan sát.

## Các lớp kiểm tra

Checkpoint hiện hành T07 (27/11/2026): verify122 tests PASS, TransferActivityIT25. TRF01/02, OWN01 cho hai ví, IDEM01/02/03, transfer-vs-expense/close, reverse transfers và timeline không lặp/không goal/deleted; đủ4sort keys và overlapping IDs qua page PASS. Runtime254 T07+239 T06+128 wallet+113 auth PASS. Xem [T07_VERIFICATION.md](T07_VERIFICATION.md); không suy đây là report T09 hoặc Android đã chạy.

Checkpoint hiện hành T06 (26/11/2026): verify PASS97 tests, TransactionFlowIT25. Bao phủ TX01/02/03/04/05, OWN01 cho transaction và IDEM01/02/03, strict dates/JSON/note/version, paging/filter/softdelete, nguồn/đích khi đổi ví và close vs ledger concurrency. Runtime schema239 T06+128 wallet+113 auth PASS. [T06_VERIFICATION.md](T06_VERIFICATION.md) ghi kết quả thật; Android nhập tay end-to-end chưa chạy, không suy từ HTTP suite.

Checkpoint T05 (19/11/2026): verify PASS72 tests gồm WalletFlowIT16; HTTP/MySQL thật kiểm tra WAL01/02, OWN01 cho ví, IDEM01/02/03, concurrent stale rename, close chờ khóa rồi đọc committed ledger, formula không nhân SUM và strict input. check:wallet-runtime PASS128 samples, auth runtime113 PASS. Xem [T05_VERIFICATION.md](T05_VERIFICATION.md); không coi fixture SQL là đã triển khai hoặc kiểm thử API T06–T08.

- Unit: financial policy, money/date parsing, goal status, token expiry bằng Clock.
- Web/security: validation, status code, DTO serialization, JSON error cả ở filter.
- Integration: MySQL Testcontainers cùng version, migrations, repository queries, locks và transaction.
- Contract: OpenAPI lint/validate + example schema validation + mapping response thực.
- Smoke: React Native Android → server, không chỉ Swagger.

T11: fullverify215tests PASS; ma trận P0backend và giới hạn Android/GroqCloud tại [T11_VERIFICATION.md](T11_VERIFICATION.md). READY là formđủthôngtin, kiểm funds diễn ra lúcconfirm writer tài chính.

Testcontainers cần Docker daemon; nếu thiếu ghi BLOCKED_ENV cho kiểm tra đó, không giả pass.

## Ma trận P0 — bắt buộc trước bàn giao

| ID | Tình huống | Kết quả |
|---|---|---|
| AUTH01 | login đúng/sai, email duplicate | token hợp lệ / 401 chung / 409 |
| AUTH02 | access expired, sai signature/iss/aud | từ chối đúng code |
| AUTH03 | refresh rotate rồi dùng token cũ | revoke session; access mới của session cũng bị chặn |
| AUTH04 | logout rồi dùng access chưa hết hạn | bị chặn ngay; session khác vẫn hoạt động |
| AUTH05 | đăng ký tính một lượt/request;5lượt trong60s, request6bịchặn, qua cửa sổ nhận lại | regression T11; không tạo user cho request bị chặn |
| AUTH05 | đăng ký5request trong cửa sổ, request6 bị chặn, sau60giây đặt lại; mỗirequest tính một lượt | 201/429/reset; regression T11 |
| OWN01 | A dùng ID ví/giao dịch/goal của B | 404; DB không đổi |
| DB01 | migrate database trống rồi migrate lại | đúng schema, không seed trùng |
| WAL01 | BIDV300k + MB500k + cash200k | tổng 1 triệu |
| WAL02 | close ví còn tiền/phân bổ; sửa openingBalance | từ chối; không mất lịch sử |
| TX01 | tạo/sửa/xóa khoản chi | balance và available đúng |
| TX02 | xóa/giảm khoản thu sau khi đã chi/phân bổ | chặn nếu available âm |
| TX03 | sửa giao dịch từ ví A sang B | khóa và kiểm tra cả hai, version đúng |
| TX04 | hai khoản chi150k cùng lúc, ví available200k | một thành công, một conflict; cuối 50k |
| TX05 | hai update cùng version | đúng một thành công, một STALE_RESOURCE |
| IDEM01 | cùng key, cùng payload đồng thời | đúng một bản ghi, response replay nhất quán |
| IDEM02 | cùng key, khác payload/path | 409, không ghi thêm |
| IDEM03 | lỗi sau insert trước commit | toàn bộ rollback; retry cùng key có thể thành công |
| SAV01 | goal gắn ví SAVINGS; thử đổi ví/nhập ví khác vào entry/rút vượt net goal | từ chối; không dùng phần tiền thuộc goal khác |
| SAV02 | allocate và expense đồng thời cùng ví | không âm available |
| SAV03 | completed rồi release; archive khi còn tiền | status tính lại; archive bị chặn |
| TRF01 | chuyển100k MB→BIDV | tổng không đổi, thu/chi không tăng |
| TRF02 | lỗi giữa chừng / hai transfer ngược chiều | không ghi một nửa, không treo vô hạn |
| REP01 | nhiều transactions và goal_entries cùng ví | SUM không nhân dòng join |
| REP02 | tháng trống, filter ví, biên tháng/múi giờ | số liệu đúng, không lệch ngày |
| VOI01 | parse READY / thiếu amount / ví mơ hồ | chưa ghi tiền; field thiếu được trả rõ |
| VOI02 | provider timeout/invalid JSON/audio lớn | lỗi có kiểm soát, không secrets/log audio |
| VOI03 | bản nháp UNKNOWN; câu chuyển MB sang Tiết kiệm | UNKNOWN không ghi sổ; TRANSFER cần hai ví, không tạo thu/chi |

TRF và SAV đã được xác nhận theo D06/D07. Nếu đổi scope, phải có quyết định mới; không bỏ test âm thầm.

## Dữ liệu và đo hiệu năng

Fixture riêng theo test, reset DB biệt lập. Test concurrency dùng barrier/latch và hai connection/transaction thật; chạy song song hai method trong cùng transaction không chứng minh được lock.

Tạo bộ khoảng 10.000 giao dịch/user cho thử query/pagination (không là cam kết tải). Ghi số query và latency môi trường thực. Không đặt mục tiêu p95 giả khi chưa có baseline.

## Lệnh dự kiến sau khi có skeleton

~~~powershell
cd backend_app
.\mvnw.cmd test
.\mvnw.cmd verify
~~~

Tên test unit kết thúc Test; integration kết thúc IT và chạy bằng Failsafe ở verify. Không ghi “verify pass” nếu profile đã skip integration. Trước bàn giao phải chạy verify với Docker hoạt động.

## Bằng chứng T03 — 18/11/2026

Maven verify đã chạy 3 smoke tests và 33 DatabaseMigrationIT trên MySQL Testcontainers 8.0.36, không skip: migration V1–V4, chạy lại 0 migration, seed đúng 11 categories, Hibernate validate, 10 entity mapping, 11 FK/RESTRICT/indexes, CHECK/unique/null/overflow, DECIMAL(19,0), JSON object, UTC/date và optimistic version với hai persistence context. Xem T03_VERIFICATION.md.

Các test constraint kiểm tra SQL error code: MySQL CHECK 3819 có thể được Spring 6.1 bọc bằng UncategorizedSQLException (HY000), không luôn là DataIntegrityViolationException. Không nới SQL constraint để làm test pass. T03 chưa chứng minh lock ví/ownership/balance/atomic transfer; các hàng AUTH/WAL/TX/SAV/TRF nghiệp vụ vẫn thuộc task sau.

## Bằng chứng T04 — 18/11/2026

Verify PASS 55 tests: AuthConfigTest1 +AuthRateLimiterTest5 +smoke3 ở Surefire, AuthFlowIT13 +DatabaseMigrationIT33 ở Failsafe. Không skip. AuthFlowIT dùng HTTP thật, MySQL8.0.36, MutableClock và hai refresh request có barrier; xác nhận rotate/reuse commit revoke/logout từng session/TTL-skew/rate/schema-json/input Unicode/log không credential. Unit config kiểm tra key >=32 byte Base64 và limiter bounded/reset bằng Clock.

AuthFlowIT ghi response đã che token trong target/t04-http-examples.json; npm.cmd run check:auth-runtime đối chiếu với OpenAPI frozen, đủ5 operation T04. Test profile BCrypt4 để kiểm tra hành vi; production/default12 chưa benchmark. Xem T04_VERIFICATION.md, chưa coi đây là Android/staging hoặc test tài chính.
