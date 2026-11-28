# T02 — bằng chứng kiểm tra và giới hạn

Checkpoint 18/11/2026: **1.0.0 FROZEN, T02 DONE** theo xác nhận trực tiếp của người dùng đại diện nhóm sau khi review rc.1. Không bắt đầu T03.

## Đối chiếu code

- Đã đọc pom, main/package, SecurityConfig, RequestLoggingFilter, GlobalExceptionHandler và báo cáo surefire T01. Giữ Boot 3.2.3/Java 21/Maven, toàn bộ Java/config runtime/Compose/.env.
- T01 chỉ GET /actuator/health public/status-only và X-Trace-Id; business paths vẫn deny. Vì chưa có controller nghiệp vụ, không dùng springdoc sinh spec từ code rồi coi là đầy đủ.
- ApiError trong contract là hợp đồng đích, khác fallback ProblemDetail/security 403 T01; sẽ triển khai tại T04 và endpoint tương ứng. Các success/error nghiệp vụ trong spec là ví dụ mock, không phải response đã gọi được.
- Không có Git repository: git status --short thất bại, không có Git diff hoặc commit. Không đọc giá trị secret trong .env.

## Lệnh đã chạy

Các lệnh npm chạy trong documents/backend/contracts, Python chạy từ root dự án.

| Lệnh | Kết quả |
|---|---|
| node --version | v22.20.0 |
| npm --version (PowerShell npm.ps1) | Thất bại do execution policy; dùng npm.cmd, không thay policy |
| npm.cmd install --ignore-scripts với cache cục bộ | PASS, tạo package-lock, 46 packages; không chạy lifecycle scripts |
| npm.cmd ci --ignore-scripts --cache .npm-cache | PASS: cài lại từ lockfile bằng đúng lệnh bàn giao; sau đó generate/check đều PASS |
| npm.cmd run generate | PASS, sinh types từ OpenAPI |
| npm.cmd run check | PASS, validate + kiểm tra types sinh khớp + tsc strict/noEmit |
| python documents/backend/validate_docs.py | PASS cho 19 Markdown/link/UTF-8, POM template, fixtures; không phải backend test |
| git status --short | Thất bại: không phải Git repository |

## Nội dung kiểm tra

- OpenAPI 3.0.3 qua Swagger Parser; local refs resolve, không external refs/circular schema. 21 paths/30 operations khớp 29 operation catalog nghiệp vụ và health hiện có; operationId unique.
- 66 schema có examples; parameter/request/response/error và fixtures đều có schema validation. Tổng **583 lượt examples/probes hợp lệ** (có lặp lại do dùng chung response/schema), không phải 583 test backend.
- **27 payload sai bị từ chối**: ID/tiền number, leading zero/âm/quá giới hạn/định dạng tiền sai, date sai, timestamp không UTC, UNKNOWN trong ledger, owner injection, null amount, thiếu note ở PATCH, source/openingBalance/walletId bất biến bị gửi sai, READY thiếu dữ kiện, UNKNOWN READY, activity sai shape.
- Kiểm tra Bearer/public endpoints, Idempotency-Key required cho tạo tiền, path/query/required/version, 204 không content, X-Trace-Id, Retry-After cho 429.
- Kiểm tra sinh lại types không khác file hiện có; TypeScript 5.9.3 strict/noEmit bao gồm generated types, aliases và type-level probes. Không tự viết DTO shape thứ hai trong mobile-contracts.ts.
- Tổng fixture ví dùng BigInt, không dùng Number cho tiền. Nullability draft, signed net và biên input/response money được probe.

## Chưa chạy hoặc chưa chứng minh

- Không chạy Maven/MySQL mới trong T02: không thay backend Java/resources/pom. 3 tests PASS của T01 là bằng chứng lịch sử đã đọc, không tính lại thành kết quả T02.
- Chưa gọi API nghiệp vụ, chưa kiểm tra response runtime so OpenAPI, chưa tích hợp Android/mobile, chưa có staging URL. Không có Swagger UI tại localhost.
- Schema/types không thực thi các bất biến liên resource: owner, ví SAVINGS, hai ví khác nhau, đủ khả dụng, idempotency/revoke/lock/rollback. Những kiểm tra đó thuộc T03–T11.
- Mật khẩu <=72 byte UTF-8, ngày theo hôm nay, tổng/rounding, file thực/duration/MIME cần service/provider tests. Binary example chỉ placeholder, không phải file ghi âm đã test.
- Người dùng đã xác nhận freeze trực tiếp; xem T02_REVIEW.md. Điều này xác nhận contract, không phải bằng chứng API nghiệp vụ đã triển khai.

## Kiểm tra lại sau freeze 18/11/2026

- So sánh cấu trúc OpenAPI trước/sau freeze bằng script: request/response schema, paths và examples không đổi; chỉ release metadata và mô tả quyết định đã xác nhận thay đổi.
- npm.cmd run generate rồi npm.cmd run check: PASS cho bản 1.0.0 (583 lượt hợp lệ, 27 payload sai bị từ chối, types khớp file, TypeScript strict/noEmit PASS).
- python documents/backend/validate_docs.py: PASS cho 19 Markdown và kiểm tra liên quan.
- Không chạy lại Maven/MySQL; không thay Java/resources/pom/Compose hoặc triển khai endpoint nghiệp vụ.

## Tự kiểm tra

Theo [contracts/README.md](contracts/README.md): npm.cmd ci --ignore-scripts --cache .npm-cache rồi npm.cmd run check. Không cần bật Docker. Mở [openapi.json](contracts/openapi.json) trong IDE hoặc import vào Swagger Editor để review; chưa có API nghiệp vụ để bấm Try it out thành công.
