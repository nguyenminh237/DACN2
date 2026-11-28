# Lịch sử hợp đồng API

## 28/11/2026 — T11 sửa rate limit đăng ký, không đổi contract1.1.0

AuthService.register bỏ lần gọi registrationlimiter bị trùng. Với mặc định5request/phút/IP, năm request được tính đúng một lượt mỗi request; request thứ6 trả429 như đã công bố. Không đổi payload/path/status/errorcode hoặc ngưỡng cấu hình. RegressionHTTP/MySQL và demo đóng gói đã kiểm chứng; xem [T11_VERIFICATION.md](T11_VERIFICATION.md).

## 28/11/2026 — T10 Groq, contract1.1.0 giữ shape

POSTvoice/parse có thể trả bản nháp bằng Groq STT + LLM khi VOICE_PROVIDER=groq và có key. Defaultstub503 giữ; timeout504, upstream429 và các lỗi502 dùng status/code đã khai báo. Không endpoint/schema/security/version mới, chỉ descriptions/implementation/deferredmetadata và TScomments. Public draft vẫn do backend kiểm tra, không ghi tài chính. Chưa real-provider smoke; xem [T10_GROQ.md](T10_GROQ.md).

## 0.1-draft — 15/11/2026

- Khởi tạo tài liệu, chưa có API chạy.
- Chuyển từ một ví sang nhiều ví; giao dịch bắt buộc walletId.
- Bổ sung tổng tài sản nhiều ví, refresh token và session revocation.
- D06/D07/D16 đã xác nhận: mỗi goal gắn một ví tiết kiệm; có transfer; UNKNOWN chỉ ở bản nháp trước ghi sổ.
- Thêm wallets.kind; goals.walletId bất biến; goal entry không nhận walletId từ client.
- Bản nháp AI có actionType INCOME/EXPENSE/TRANSFER/UNKNOWN; không lưu UNKNOWN vào ledger.
- Contract còn ở v0.1-draft, cần xuất/validate OpenAPI ở T02.
- Chưa phát hành OpenAPI hoặc SDK sinh tự động.

## Ghi chú kiến trúc — 16/11/2026 (không đổi version API)

Đổi tên module sở hữu endpoint theo cấu trúc chức năng: auth/user/wallet/category/transaction/transfer/saving/report/voice. Không đổi HTTP method, path, payload, status code hoặc schema; mobile không cần đổi cách gọi API.

## T01 — 16/11/2026 (health kỹ thuật)

- GET `/actuator/health` public, HTTP 200 khi UP, body chỉ có status; không lộ component/details. DB lỗi khiến health DOWN/503 theo Actuator.
- Chỉ expose health; các đường dẫn khác hiện bị chặn (403). Response có `X-Trace-Id` do server sinh.
- API nghiệp vụ vẫn 0.1-draft; T02 chưa thực hiện. Không đổi schema dữ liệu tài chính.

## T01 — 16/11/2026 (health kỹ thuật)

- GET `/actuator/health` public, HTTP 200 khi UP, body chỉ có status; không lộ component/details. DB lỗi khiến health DOWN/503 theo Actuator.
- Chỉ expose health; các đường dẫn khác hiện bị chặn (403). Response có `X-Trace-Id` do server sinh.
- API nghiệp vụ vẫn 0.1-draft; T02 chưa thực hiện. Không đổi schema dữ liệu tài chính.

## 1.0.0-rc.1 — ứng viên review, 18/11/2026

- Từ catalog v0.1 tạo OpenAPI 3.0.3 máy đọc: 30 operations, 66 schemas, request/response/error, required/nullability, parameters/headers/security và examples. Chưa freeze hoặc phát hành API nghiệp vụ.
- Người dùng xác nhận X-Trace-Id theo T01 thay tên X-Request-Id của bản nháp; mobile đọc header mới nếu đã dựng theo tên cũ.
- Sinh openapi.generated.ts; mobile-contracts.ts xuất aliases từ types sinh. Note optional ở create theo BUSINESS_RULES, required nullable ở PATCH/response; source không có trong update, walletId không có trong goal update/entry create. Client không gửi owner/computed fields.
- Tách input money (tối đa 15 chữ số) và response money (tối đa 19 chữ số); net là signed string. UNKNOWN chỉ draft và không READY; READY phải đủ payload, missingFields rỗng, vẫn cần xác nhận trước ghi tiền.
- Thêm tooling validation/examples/regeneration/typecheck có lockfile và hướng dẫn mobile mock. Fixtures chỉ là dữ liệu giả lập.
- Chưa có API triển khai để gọi các operation nghiệp vụ; chưa sửa fallback lỗi T01, chưa thêm Swagger runtime. Không có migration DB hoặc breaking change trên API nghiệp vụ đang chạy.
- Người dùng sẽ đại diện nhóm review sau khi xem kết quả; D13/transfer ordering còn chờ review, audio MIME/duration chờ T10. Ghi freeze chính thức trong entry tiếp theo sau xác nhận.

## 1.0.0 — frozen, 18/11/2026

- Người dùng đại diện nhóm xác nhận trực tiếp sau review rc.1. Freeze spec, package/lockfile và fixture metadata thành 1.0.0; ghi x-freeze-approval và sinh lại types.
- Xác nhận D13 (số dư đầu/kind bất biến, đóng ví khi balance=allocated=0, giữ lịch sử), transfer append-only và sort occurredOn DESC,id DESC; giữ X-Trace-Id và quy tắc note đã review.
- Không đổi paths/request/response shape hoặc examples so với rc.1; mobile không cần đổi payload từ bản ứng viên. Mọi thay đổi contract tiếp theo phải có review/version/changelog.
- MIME/duration audio vẫn OPEN T10. Freeze không triển khai API nghiệp vụ hoặc migration; chỉ health T01 đang có runtime.
- Chạy lại generate/check và validate_docs.py: PASS; T02 DONE, dừng trước T03.

## T03 — schema/mapping, 18/11/2026 (không đổi API version)

- Thêm migration V1–V4, entity/enums và MySQL integration tests. Contract v1.0.0 giữ nguyên; không thêm endpoint, không đổi request/response/status/security.
- Bảng và entity không phải API đã chạy. Chưa triển khai auth/financial services, không trả JPA entity trực tiếp. Mobile không cần đổi payload/types do T03.

## T04 — triển khai auth/profile, 18/11/2026 (giữ v1.0.0)

- Triển khai POST /auth/register, /auth/login, /auth/refresh, /auth/logout và GET /me theo shape/status đã freeze; JWT HS256 và session active check, refresh rotation/reuse revoke, logout204 không body, ID string.
- Thay fallback ProblemDetail/T01 deny response bằng ApiError chuẩn ở MVC/security. Protected paths không có Bearer trả401; có JWT/session hợp lệ nhưng không được phép trả403. X-Trace-Id khớp error.traceId; 429 có Retry-After.
- Giữ nguyên request/response schemas, không tăng version. OpenAPI/descriptions/x-implementation-status và types comments được cập nhật cho5 operation; các API tài chính/voice vẫn planned. Runtime response samples đã che token được kiểm tra against schema.
- Không sửa migrations, không thêm financial endpoints hoặc API T05. D12/rate defaults đã được người dùng xác nhận; mặc định configurable trong .env.example.

## Swagger UI — 18/11/2026 (không đổi contract v1.0.0)

Thêm UI local /swagger-ui/index.html và GET /openapi.json tải đúng file frozen, cùng GET assets/config cần thiết. Không đổi business endpoint/payload/schema/security; /v3/api-docs suy ra tự động vẫn bị chặn, các API task sau chưa mở. Verify PASS56 tests; hướng dẫn SWAGGER_TEST.md.

## T05 — ví/danh mục, 19/11/2026 (giữ v1.0.0)

- Triển khai POST/GET wallets, GET/PATCH wallets/{id}, POST wallets/{id}/close, GET categories đúng contract đã freeze; authentication/ownership, ID/tiền string, version và điều kiện đóng ví. Không thêm API task sau hoặc migration.
- Idempotency-Key UUIDv4 scope owner; hash method/path/payload chuẩn hóa, retry trả201/snapshot gốc; đổi payload/path409 IDEMPOTENCY_KEY_REUSED. Tên ví trùng409 CONCURRENT_MODIFICATION với thông báo chọn tên khác; stale409 STALE_RESOURCE; còn tiền409 WALLET_NOT_EMPTY. Không thêm mã lỗi/schema/status mới.
- Đánh dấu metadata implemented-t05 cho6 operation, đồng bộ description info/tag và regenerate types; semantic contract so trước/sau không đổi khi bỏ description/x-implementation-status. Thêm check:wallet-runtime đối chiếu response HTTP thật với frozen schema; hướng dẫn T05_WALLETS.md. API tài chính T06–T10 vẫn planned.

## T06 — thu/chi, 26/11/2026 (giữ v1.0.0)

- Triển khai POST/GET transactions, GET/PATCH/DELETE transactions/{id}; CRUD INCOME/EXPENSE, owner-scoped filters/paging, version và soft delete theo frozen shape/status. PATCH note required nullable/source immutable; DELETE version trong query,204 không body/lần hai404.
- Create dùng idempotency nguyên tử; update đổi ví kiểm cả nguồn/đích, khóa tăng dần và kiểm pointer/version sau chờ. Chặn âm khả dụng/overflow, sửa/xóa lịch sử ví đóng; không thêm mã lỗi ngoài catalog. Read giữ labels category inactive cho lịch sử.
- Chỉ cập nhật5 implementation statuses/descriptions và regenerate types; so semantic JSON bỏ description/x-implementation-status hoàn toàn bằng source T05. Không migration hoặc đổi stack. Runtime samples239 T06 khớp schema; verify97 tests PASS. Hướng dẫn T06_TRANSACTIONS.md, bằng chứng T06_VERIFICATION.md; chưa có API T07 trở đi hoặc Android end-to-end.

## T07 — transfer/activity, 27/11/2026 (giữ v1.0.0)

- Triển khai POST/GET transfers và GET activities đúng contract đã freeze, Bearer/session/owner, delta nguyên tử, available/precision và idempotency. Không transfer detail/PATCH/DELETE; điều chỉnh bằng transfer ngược. Không tạo income/expense hoặc phí.
- List transfer sort occurredOn DESC,id DESC; activity UNION ALL, mỗi live transaction/transfer một item, không allocation; sort occurredOn DESC,createdAt DESC,kind ASC,recordId DESC. Filter/page/closed history và shape kind/record giữ nguyên, không thêm bảng activity.
- Chỉ3 implementation statuses/descriptions và types comments đổi; semantic JSON bỏ description/x-implementation-status bằng T06 source. Không migration/stack/new error codes hoặc API T08/T09/T10. Verify122 tests và254 runtime T07 samples PASS. Hướng dẫn T07_TRANSFERS.md, bằng chứng T07_VERIFICATION.md; chưa Android/staging/dev-volume flow.

## Khi cập nhật

Ghi ngày/version, endpoint/field đổi, breaking hay additive, migration frontend cần làm, ngày thống nhất giữa backend và mobile. Không chỉnh tên trường âm thầm.

## T08 — 27/11/2026 (triển khai saving; giữ v1.0.0)

- Thêm runtime7 operation goal/create-list-detail-update-archive và entry/create-list theo contract frozen; tổng27 implemented,3 planned. Không đổi method/path/request/response/status/security shape. Chỉ metadata implemented-t08/descriptions và generated comments đổi; semantic comparison PASS.
- Goal gắn một SAVINGS wallet; ALLOCATE/RELEASE không thành thu/chi, không đổi total balance. Current/remaining/progress/status động; entries append-only/idempotent; archive net0, version metadata/ownership/locks. Không schema migration, không triển khai overview/monthly/voice. Xem T08_SAVING.md/T08_VERIFICATION.md/STATE.md.

## 1.1.0 — 28/11/2026: khôi phục mục tiêu

- Người dùng yêu cầu bổ sung restore sau khi thảo luận archive. Thêm POST /api/v1/goals/{id}/restore (JWT, body VersionInput, response200 GoalResponse). Version cũ409, foreign/missing404, ví đóng409, invalid400; không cần Idempotency-Key.
- Clear archivedAt, giữ ID/wallet/deadline/entries/tiền; không tự ALLOCATE, active/current-version no-op. Các API/request/response/security/schema1.0.0 cũ giữ nguyên, snapshot frozen ở contracts/releases/openapi-1.0.0.json; validator so tương thích từng operation/components. Tổng31operation/28implemented/3planned. Generated TS/manifest/fixture metadata đồng bộ1.1.0.
- Không schema migration, không T09. Hướng dẫn và giới hạn: T08_RESTORE.md/STATE.md.

## T09 — 28/11/2026 (runtime báo cáo, giữ1.1.0)

Thực thi GET /overview và GET /reports/monthly theo spec có sẵn; tổng30implemented/1voice planned. D24 chốt recent5toàn lịch sử. Current wallet totals và month/recent cùng snapshot; monthly chỉ live thu/chi theo occurredOn, ownerfilter/category percentage. Transfer/opening/entries không thành thu/chi. Chỉ statuses/descriptions/types comments thay đổi, structural1.1.0 trước/sau giữ nguyên và compatibility1.0.0 PASS. Không migration/schema/version mới. Xem T09_REPORTS.md/T09_VERIFICATION.md/STATE.md.

## T10 — 28/11/2026 (adapter/default503stub, giữ1.1.0)

POST /voice/parse nay có controller/JWT/multipart validation/VoiceParserClient và default503 VOICE_UNAVAILABLE. Chưa STT/NLP/LLM thật, mock chỉ src/test; không ghi ledger. D25/D26 xác nhận phạm vi và WAV PCM16mono16kHz/30giây/10MiB/file,11MiBrequest. Draft policy tự dựng status/missing/UUID và scope wallets/categories; timeout504/invalid502/saturation429; hintclosed400 theo catalog, không thêm409. Chỉ status implemented-t10-stub/descriptions/deferred decision đổi, generated comments và tooling đồng bộ; structural1.1.0/1.0.0compatibility PASS. Không version/schema/migration mới. Xem T10_VOICE.md/STATE.md.
