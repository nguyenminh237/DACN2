# Kế hoạch thực hiện theo task

Bàn giaoGitHub: https://github.com/nguyenminh237/DACN2 nhánhmain đã pushsource; clone sạch215tests/npmcontract/types/Postman PASS. Hướng dẫn [GITHUB_HANDOFF.md](GITHUB_HANDOFF.md), bằng chứng [GITHUB_VERIFICATION.md](GITHUB_VERIFICATION.md). Mỗi người chạybackendlocal để tránh phíhosting; T11 vẫnIN_PROGRESS vì Android/URLAPI dùngchung chưa nghiệmthu.

Bổ sung bàn giaoGitHub: người dùng cung cấp repo https://github.com/nguyenminh237/DACN2 để frontend clone/chạy local, chưa chi phíhosting. Đang chuẩn bị source sạch và hướng dẫn [GITHUB_HANDOFF.md](GITHUB_HANDOFF.md); trạng thái push thực tại STATE.md. T11 vẫn IN_PROGRESS cho phần Android/URL chưa nghiệm thu.

Checkpoint T11 — 28/11/2026: **backend local và demo Docker PASS; T11 IN_PROGRESS**, chưa URLstaging/Android. Fullverify215tests không lỗi/skip; demo63HTTPresponses phủ31operations khớp contract1.1.0. Sửa doublecount rate limit đăng ký, thêm regression; chuẩn bị Postman31request và demo2user riêng. Xem [T11_HANDOFF.md](T11_HANDOFF.md), [T11_VERIFICATION.md](T11_VERIFICATION.md) và STATE.md. Người dùng chưa chọn server và xác nhận chưa có Android sẵn; D15 cònOPEN. Các checkpoint trước là lịch sử.

T00–T09 DONE backend local; T10 adapterstub/Groq đã triển khai, GroqCloud thật chưa kiểm chứng. Chỉ đang làm T11, không mở task tiếp. Các số test trong hàng task cũ là bằng chứng lịch sử của task đó.

| ID | Phụ thuộc | Thời lượng dự kiến | Việc phải làm | Kết quả và kiểm tra để DONE |
|---|---|---|---|---|
| T00 | Không | 0.25 ngày | Đã chốt D06/D07/D16, ghi đáp án và đồng bộ; rà đề xuất package/MySQL tag khi bắt đầu T01 | Nghiệp vụ chốt; D15 về deadline/staging còn mở |
| T01 DONE (local) | T00 về toolchain | 0.5–1 ngày | Hoàn thiện ứng dụng có sẵn tại backend_app; giữ main/package/Wrapper; config env; Compose MySQL; health; common/config và common/exception; không sinh module rỗng | verify PASS, 3 test MySQL thật, 0 skip; Compose healthy; HTTP health 200; xem T01_VERIFICATION.md. Hướng dẫn máy mới đã viết, chưa chạy trên máy thứ hai |
| T02 DONE | T00 | 0.5–1 ngày | OpenAPI 3.0.3 v1.0.0 frozen; 30 operations/66 schemas; types TS sinh từ spec; validation/examples/typecheck PASS | Người dùng đại diện nhóm xác nhận freeze 18/11/2026; metadata và types đã đồng bộ, kiểm tra lại PASS; mobile dùng mock theo v1. Xem T02_REVIEW.md/T02_VERIFICATION.md; chưa có API nghiệp vụ |
| T03 DONE | T00,T01 | 0.75–1 ngày | V1–V4 cho 10 bảng, 11 FK RESTRICT, CHECK/unique/index; 10 entity/5 enums/3 mapped superclasses; seed 11 categories; Maven Failsafe DatabaseMigrationIT | verify PASS: 3 smoke +33 IT, 0 lỗi/skip; migrate trống và chạy lại không đổi, Hibernate validate, mapping/DECIMAL/JSON/UTC/constraints/version PASS. Xem T03_DATABASE.md/T03_VERIFICATION.md; DB dev chưa tự áp |
| T04 DONE | T02,T03 | 1–1.5 ngày | Register/login/HS256 JWT/refresh rotation/session revocation/me; ApiError MVC/security; mặc định TTL/BCrypt/rate-limit đã xác nhận, configurable/Clock; /me đọc flag ví tối thiểu | verify PASS: 9 unit/smoke +46 IT=55, 0 lỗi/skip; runtime response schema PASS; concurrent refresh/reuse/logout/expiry/invalid claims/rate/log/Unicode PASS. Xem T04_AUTH.md/T04_VERIFICATION.md; chưa Android/staging/dev volume; dừng trước T05 |
| T05 DONE | T04 | 0.5–0.75 ngày | Tạo/list/detail/rename/close ví và danh mục active; owner/version/strict input; walletSetupRequired; common/idempotency nguyên tử; D11 đã xác nhận, chưa áp50ví | verify PASS72 tests (WalletFlowIT16), ba ví1triệu/close/ownership/formula/concurrent create/stale rename/rollback PASS; runtime schema128 T05+113 auth PASS. Xem T05_WALLETS.md/T05_VERIFICATION.md; dừng trước T06 |
| T06 DONE (backend local) | T05 | 1–1.5 ngày | Thu/chi CRUD, filter/paging, update version, soft delete, wallet→transaction locks/invariants, idempotency | verify97 tests PASS (TransactionFlowIT25), số dư/owner/expenses đồng thời/đổi ví/stale/rollback PASS;239 runtime samples T06 khớp contract. Mobile nhập tay end-to-end CHƯA CHẠY; xem T06_TRANSACTIONS.md/T06_VERIFICATION.md. Dừng trước T07 |
| T07 DONE (backend local) | T06,D07=CONFIRMED | 0.5–0.75 ngày | Transfer nguyên tử/create-list, activity timeline, idempotency, cùng owner/active/available, khóa ID tăng | verify122 tests PASS (TransferActivityIT25), conservation/rollback/concurrent opposite/expense/close/owner/timeline không lặp PASS;254 runtime samples T07 khớp v1. Chưa Android/staging/dev flow; xem T07_TRANSFERS.md/T07_VERIFICATION.md. Dừng trước T08 |
| T08 DONE (backend local) | T06,D06=CONFIRMED | 0.75–1 ngày | Goal gắn một ví SAVINGS; entries; allocate/release; archive/restore; trạng thái tính động | verify153 tests PASS (SavingFlowIT31), ví1triệu/2goals/status/version/owner/rollback/key/races PASS; runtime T08 khớp contract. Không đổi ví; release không vượt net riêng goal; không âm available; entries không thành thu/chi. Xem T08_SAVING.md/T08_VERIFICATION.md; chưa Android/staging; dừng trước T09 |
| T09 DONE (backend local) | T07,T08 | 0.5–0.75 ngày | Overview nhất quán và monthly/category reports; queries/projections; index review | verify176tests PASS (ReportFlowIT17), fixture1070000/120000/950000, snapshot concurrent SUM/breakdown/labels, month boundaries/owner/precision PASS;10k fixture/EXPLAIN/call count đã rà. Xem T09_REPORTS.md/T09_VERIFICATION.md; chưa Android/staging/dev flow; dừng trước T10 |
| T10 DONE (adapter local; live smoke pending) | T02,T06 | Stub + Groq bổ sung | Voice provider stub/groq, STT→strictJSON LLM→draft, WAV limits/policy/noledger; custom pipeline để sau | Theo D27 bổ sung Groq; fullverify214tests PASS,14transport/config +1GroqFlowIT mới;5HTTPsamples qua upstreamgiả khớp1.1.0. Chưa gọi GroqCloud thật/Android/staging; user tự đặt key, xem T10_GROQ.md/T10_GROQ_VERIFICATION.md. T11 đang kiểm chứng riêng |
| T11 IN_PROGRESS | T04–T10 phần đã chốt | 1–2 ngày | Integration/security/concurrency suite; demo đóng gói; bàn giao; URL và Android smoke | Backend local PASS215tests, demoDocker63responses/31operation, Postman31request/schema PASS; sửa doublecountregistration, P0 backend có evidence. URLHTTPS/staging và Android NOT_RUN, D15OPEN; không đánh dấu DONE. Xem T11_HANDOFF.md/T11_VERIFICATION.md |

## Cập nhật tài liệu đã hoàn thành — 16/11/2026

DOC-SAV-01: làm rõ nhãn “TK tiết kiệm”, currentAmount/targetAmount và cách người dùng tự tăng/giảm phân bổ. T08 phải nghiệm thu ví 1.000.000, khẩn cấp 200.000/500.000 (40%), laptop 400.000/20.000.000 (2%), còn 400.000 chưa phân bổ; tổng target lớn hơn số dư vẫn hợp lệ. T08 backend local đã nghiệm thu bằng SavingFlowIT; Android/staging chưa chạy.

DOC-ARCH-01: chuyển sang module chức năng, mỗi module có controller/service/repository/dto/entity; đồng bộ kiến trúc, database, API ownership, prompt vibe coding và tài liệu ngữ cảnh. Đây là task tài liệu, không đánh dấu T01–T11 hoàn thành.

Phân bổ task: T04 → auth/user; T05 → wallet/category/common.idempotency; T06 → transaction; T07 → transfer và report cho activity timeline; T08 → saving; T09 → report; T10 → voice. T03 đặt entity/repository trong module sở hữu, migration dùng chung thư mục resources/db/migration.

## Các mốc bàn giao từng phần

Hỗ trợ test Swagger (18/11/2026): đã thêm UI đọc contract frozen và smoke test, verify PASS56 tests. Xem SWAGGER_TEST.md; đây là công cụ test 6 API hiện có, không phải bắt đầu T05.

- M0 sau T02: contract và fixtures để mobile xây giao diện; chưa có server thì ghi rõ.
- M1 sau T04/T05: đăng nhập và ví chạy thật.
- M2 sau T06: luồng thu chi đầy đủ; đây là ưu tiên đầu.
- M3 sau T07–T09: nhiều ví, tiết kiệm và báo cáo.
- M4 sau T10–T11: voice và bản demo cuối.

Không giữ toàn bộ backend đến ngày cuối mới đưa bạn mobile.

## Nếu thời gian thiếu

Giữ auth, wallets, CRUD, số dư đúng, báo cáo cơ bản và test tiền/quyền. Voice dùng adapter stub rõ ràng; hoãn fine-tune và pipeline nâng cao. Không bỏ transaction, ownership hoặc migration để chạy theo số lượng màn hình. Thay đổi scope đã chốt phải ghi lại với người dùng.

## Definition of Done cho mỗi task

- Task có input/output cụ thể; code đúng module chức năng và các thư mục controller/service/repository/dto/entity/enums khi cần.
- Có test hành vi rủi ro liên quan, chạy được và ghi kết quả.
- API/schema thay đổi được cập nhật vào tài liệu cùng task.
- Không lỗi compile, không placeholder giả thành công.
- Người còn lại review phần contract/UX bị tác động.
- STATE.md được cập nhật với task tiếp theo và các giới hạn.

Bổ sung T08 ngày28/11/2026 DONE backend local: restore goal đã archive, contract1.1.0, verify159tests PASS (SavingFlowIT37),345saving samples đủ8operation PASS. Không mở task T09. Xem T08_RESTORE.md và checkpoint mới nhất trong STATE.md cho kiểm thử/giới hạn;153tests trong row T08 là lịch sử lượt ban đầu.

Lịch sử trước T11: checkpoint T10stub199tests, sau đó Groqadapter214tests; checkpoint T11 ở đầu tài liệu thay trạng thái “T11 chưa làm”.

T10 bổ sung Groq theo D27: adapter đã triển khai; người dùng tự đặt key và thử audio thật. Chưa có bằng chứng GroqCloud/Android. T11 hiện hành theo bảng trên.
