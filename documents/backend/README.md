# Backend và bàn giao React Native

Checkpoint T11 — 28/11/2026: **backend local và demo Docker PASS; T11 IN_PROGRESS**, chưa URLstaging/Android. Fullverify215tests không lỗi/skip; demo63HTTPresponses phủ31operations khớp contract1.1.0. Sửa doublecount rate limit đăng ký, thêm regression; chuẩn bị Postman31request và demo2user riêng. Xem [T11_HANDOFF.md](T11_HANDOFF.md), [T11_VERIFICATION.md](T11_VERIFICATION.md) và STATE.md. Người dùng chưa chọn server và xác nhận chưa có Android sẵn; D15 cònOPEN. Các checkpoint trước là lịch sử.

## Điểm bắt đầu

- [Bối cảnh dự án](PROJECT_CONTEXT.md): đọc khi mới tham gia.
- [Quyết định và lựa chọn còn mở](DECISIONS.md): biết điều gì đã được xác nhận.
- [Trạng thái thực tế](STATE.md): đọc khi tiếp tục sau khi đổi phiên/rút gọn ngữ cảnh.
- [Kiến trúc module](ARCHITECTURE.md): module chức năng chứa controller/service/repository/dto/entity, ví dụ wallet và service điều phối liên module.
- [Nghiệp vụ](BUSINESS_RULES.md): bất biến tài chính và ví dụ.
- [Thiết kế database](DATABASE.md): bảng, khóa, index, migration và đồng thời.
- [Hợp đồng API](API_CONTRACT.md): endpoint, dữ liệu, lỗi và quy tắc mobile.
- [Đăng nhập và phiên](AUTH.md): access/refresh token, rotation và logout.
- [Kế hoạch task](TASKS.md): thứ tự, phụ thuộc và nghiệm thu.
- [Quy trình vibe coding](VIBE_CODING.md): prompt, kiểm tra, checkpoint.
- [Bàn giao mobile](MOBILE_HANDOFF.md): tích hợp và checklist bàn giao.
- [Kiểm thử](TEST_PLAN.md): các trường hợp phải chứng minh.
- [Môi trường và thư viện](SETUP.md): Java/Maven/Docker và dependency.
- [Mẫu pom.xml](templates/pom.xml): mẫu kế hoạch lịch sử; không chép đè `backend_app/pom.xml`.
- [DTO TypeScript tham chiếu](contracts/mobile-contracts.ts): dùng để thảo luận và dựng mock.
- [Mẫu dữ liệu](contracts/examples.json): dữ liệu giả lập, không phải API đang hoạt động.
- [Lịch sử API](API_CHANGELOG.md).
- [OpenAPI v1.1.0 (giữ tương thích1.0.0)](contracts/openapi.json), [kiểm tra và dùng types](contracts/README.md), [biên bản xác nhận freeze](T02_REVIEW.md).
- [Database T03 từng bước](T03_DATABASE.md), [bằng chứng kiểm thử migration/mapping](T03_VERIFICATION.md).
- [Auth T04 từng bước](T04_AUTH.md), [bằng chứng kiểm thử JWT/session/rate-limit](T04_VERIFICATION.md).
- [Ví/danh mục T05 từng bước](T05_WALLETS.md), [bằng chứng kiểm thử ownership/lock/idempotency](T05_VERIFICATION.md).
- [Thu/chi T06 từng bước](T06_TRANSACTIONS.md), [bằng chứng HTTP/MySQL/concurrency](T06_VERIFICATION.md).
- [Chuyển ví/timeline T07 từng bước](T07_TRANSFERS.md), [bằng chứng conservation/rollback/concurrency](T07_VERIFICATION.md).
- [Tiết kiệm T08 từng bước](T08_SAVING.md), [bằng chứng status/locks/idempotency](T08_VERIFICATION.md).
- [Test bằng Swagger UI](SWAGGER_TEST.md): mở localhost:8080/swagger-ui/index.html (hoặc port đã chọn) và thử31 operation hiện có.

## Cách sử dụng

1. Chốt các quyết định OPEN trong DECISIONS.md trước task phụ thuộc.
2. Thực hiện T00 → T01 → T02; bàn giao contract cho mobile trước khi hoàn tất backend.
3. Mỗi lần chỉ làm một task đủ nhỏ để review.
4. Hợp đồng1.0.0 freeze18/11/2026;1.1.0 bổ sung restore28/11/2026. Hiện31operation có route; voice chọnstub/Groq, GroqCloud thật chưa kiểm chứng. Xem STATE cho checkpoint.
5. Không cần huấn luyện AI để hoàn thành các module tài chính. Tích hợp voice qua adapter sau.

## Thay đổi so với tài liệu cũ

Người dùng đã xác nhận nhiều ví, tổng hợp tài sản, refresh token, chuyển ví và mỗi mục tiêu gắn một ví tiết kiệm. UNKNOWN chỉ ở bản nháp AI. Hai PDF kế hoạch và ảnh UI trước đây là tài liệu lịch sử; vẫn tham khảo bố cục, nhưng không dùng quy tắc một ví hoặc chỉ access token để triển khai.

- [Overview/báo cáo T09 và Swagger](T09_REPORTS.md), [bằng chứng snapshot/10k queries](T09_VERIFICATION.md).

- [Voice T10: adapter/stub503 và Swagger](T10_VOICE.md), [bằng chứng mock/defaultstub/limits](T10_VERIFICATION.md).
