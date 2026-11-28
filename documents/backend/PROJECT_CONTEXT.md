# Bối cảnh dự án

Bổ sung workflowGitHub theo D28: repo đích https://github.com/nguyenminh237/DACN2, mỗi người clone và chạy backend/MySQL local; chưa muốn hostingcóphí. Hướng dẫn [GITHUB_HANDOFF.md](GITHUB_HANDOFF.md), trạng thái push thực tại STATE.md. Không chia sẻ.env/secret hoặc databasevolume; T11 chưa nghiệmthuAndroid/URLdùngchung.

Checkpoint T11 — 28/11/2026: **backend local và demo Docker PASS; T11 IN_PROGRESS**, chưa URLstaging/Android. Fullverify215tests không lỗi/skip; demo63HTTPresponses phủ31operations khớp contract1.1.0. Sửa doublecount rate limit đăng ký, thêm regression; chuẩn bị Postman31request và demo2user riêng. Xem [T11_HANDOFF.md](T11_HANDOFF.md), [T11_VERIFICATION.md](T11_VERIFICATION.md) và STATE.md. Người dùng chưa chọn server và xác nhận chưa có Android sẵn; D15 cònOPEN. Các checkpoint trước là lịch sử.

Checkpoint T10 bổ sung Groq (28/11/2026): đã thêm adapter **STT → LLM → bản nháp**, chọn `VOICE_PROVIDER=groq` và API key cục bộ để dùng; mặc định vẫn `stub`503. Giữ contract1.1.0/WAV PCM16 mono16kHz/30giây/10MiB. Test HTTP upstream giả đã PASS; **chưa gọi Groq Cloud thật/Android/staging**. Xem [T10_GROQ.md](T10_GROQ.md), [T10_GROQ_VERIFICATION.md](T10_GROQ_VERIFICATION.md) và STATE.md. Các checkpoint stub trước là lịch sử. Không làm T11.

Checkpoint hiện hành T10 (28/11/2026): **adapter + stub503 đã hoàn thành backend local; chưa tích hợp STT/NLP/LLM thật**. Người dùng chọn WAV PCM16 mono16kHz/30giây/10MiB. Contract1.1.0 giữ shape;30operation trước T10 và1voice stub. Verify199tests PASS. Xem [T10_VOICE.md](T10_VOICE.md), [T10_VERIFICATION.md](T10_VERIFICATION.md), STATE.md. Các checkpoint trước là lịch sử; dừng sau T10, không làm T11.

Checkpoint hiện hành T09 (28/11/2026): overview và báo cáo tháng/category đã triển khai backend local, contract1.1.0 giữ shape;30operation implemented/1voice planned. Verify176tests PASS. Xem [T09_REPORTS.md](T09_REPORTS.md), [T09_VERIFICATION.md](T09_VERIFICATION.md) và STATE.md. Các checkpoint cũ bên dưới là lịch sử; chưa Android/staging/dev flow. Dừng sau T09.

Lịch sử T08 restore (trước T09): contract1.1.0 bổ sung khôi phục goal theo yêu cầu28/11/2026; xem [T08_RESTORE.md](T08_RESTORE.md). Trạng thái hiện hành là checkpoint T09 ở đầu tài liệu.

## Mục tiêu

Ứng dụng di động quản lý tài chính cá nhân: thu/chi, nhiều ví, mục tiêu tiết kiệm, thống kê và nhập giao dịch bằng giọng nói tiếng Việt. Nhóm 2 người: người dùng phụ trách backend/database/điều phối AI; bạn cùng nhóm làm React Native.

## Yêu cầu đã xác nhận

- Spring Boot **3.2.3**; dependency khai báo bằng Maven `pom.xml`.
- Java **21**; MySQL chạy qua Docker.
- React Native + TypeScript phía mobile.
- Nhiều ví: ví dụ BIDV 300.000 + MB Bank 500.000 + tiền mặt 200.000 = tổng 1.000.000 VND.
- Không cho tiền khả dụng âm.
- Kiểm tra khả dụng theo từng ví. Mỗi mục tiêu gắn một ví tiết kiệm; phân bổ trong ví đó.
- “TK tiết kiệm” là nhãn phân loại của ví (kind=SAVINGS), không phải một tài khoản tiền tách ngoài ví. Người dùng tự phân bổ số dư ví cho từng mục tiêu. Hiển thị mục tiêu theo số tiền đang được phân bổ / số tiền đích; không tự chia số dư theo tỷ lệ.
- Có chuyển tiền nội bộ không phí, không tính thu/chi. UNKNOWN chỉ ở bản nháp AI trước ghi sổ.
- Access token + refresh token, thu hồi phiên khi đăng xuất.
- Module theo chức năng, mỗi module chứa controller/service/repository/dto/entity/enums khi cần; common cho phần dùng chung. Người dùng xác nhận cấu trúc này ngày 16/11/2026.
- Cần tài liệu để người khác và AI đọc được, tiếp tục sau rút gọn ngữ cảnh.
- Pipeline AI định hướng lai: STT + rule + NLP tự train + LLM dự phòng. Backend phải cô lập nhà cung cấp.

## Ranh giới

Checkpoint hiện hành T08 (27/11/2026): có thêm goal/entries/allocate/release/archive và status động; HTTP/MySQL biệt lập PASS. Chưa có overview/monthly T09 hoặc voice. Giữ contract1.0.0 và D07/D11/D21 đã xác nhận; chưa áp giới hạn50ví. Xem STATE.md và [T08_SAVING.md](T08_SAVING.md), [T07_TRANSFERS.md](T07_TRANSFERS.md); [ví](T05_WALLETS.md)/[thu chi](T06_TRANSACTIONS.md) vẫn dùng được.

Tên BIDV/MB chỉ là nhãn ví do người dùng nhập. Không có liên kết ngân hàng, truy cập tài khoản ngân hàng hoặc chuyển tiền thật. Tạo thu/chi/chuyển ví chỉ ghi sổ trong ứng dụng.

T01 có skeleton/health, T03 có migration V1–V4/entity; T04 auth/profile/errors/rate limit; T05 wallet/category/idempotency; T06 thu/chi; T07 transfer/activity; T08 saving. Verify hiện hành PASS153 tests trên MySQL Testcontainers. Phiên T08 không ghi thử lên volume dev, giữ helper -Port đã sửa; chưa Android/staging hoặc mô hình AI. Đọc STATE.md để biết bằng chứng và giới hạn.

T02 freeze OpenAPI3.0.3 v1.0.0 ngày18/11/2026. Theo yêu cầu28/11/2026, contract1.1.0 bổ sung restoreGoal, giữ nguyên các operation/schema1.0.0 và lưu snapshot cũ. Types tại documents/backend/contracts; health+5auth/profile+6wallet/category+5transaction+3transfer/activity+8saving=28 operation implemented;3 còn planned. Xem T08_RESTORE.md và STATE.md cho bằng chứng hiện hành; checkpoint153 tests phía trên là lịch sử T08 ban đầu.

## Đề xuất kỹ thuật công khai

- Một ứng dụng deploy, package theo nghiệp vụ; một database MySQL; không microservices trong MVP.
- Backend thực tế: `backend_app/`, package `com.rinminh.backend_app`, main `BackendAppApplication`, artifact hiện có `identity-service`. Giữ ứng dụng người dùng tạo; đường dẫn/package trước đây chỉ là dự kiến.
- Tiền VND nguyên; DB DECIMAL(19,0), Java BigDecimal, JSON string; ID JSON string.
- Thời gian kỹ thuật UTC; ngày giao dịch theo Asia/Ho_Chi_Minh. Không hỗ trợ đổi múi giờ trong MVP.
- Deadline 14 ngày là mốc ước lượng từ trao đổi cũ, chưa xác nhận lại; TASKS.md có effort và phần dự phòng.

## Thứ tự đọc

AGENTS.md → PROJECT_CONTEXT.md → DECISIONS.md → STATE.md → task hiện tại → tài liệu chuyên môn → code/test.

Không dựa vào trí nhớ cuộc trò chuyện để đánh dấu task hay thay đổi yêu cầu.
