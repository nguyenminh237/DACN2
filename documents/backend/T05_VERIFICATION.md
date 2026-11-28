# Bằng chứng kiểm tra T05 — 19/11/2026

Phạm vi: wallet/category/common.idempotency theo [T05_WALLETS.md](T05_WALLETS.md), giữ Boot3.2.3/Java21/MySQL8.0.36 và contract v1.0.0. Không sửa migrations V1–V4. Kết quả cuối: Maven verify BUILD SUCCESS,72 tests,0 failures/errors/skipped.

## Các lần kiểm tra

- Maven compile và test-compile PASS. Đây chưa phải bằng chứng hành vi.
- `mvnw.cmd -q -Dit.test=WalletFlowIT verify` đầu tiên dừng ở smoke do Docker engine chưa chạy: lỗi môi trường, không coi IT đã chạy. Log `backend_app/target/t05-wallet-verify.log`.
- Đã mở Docker Desktop, docker info trả engine28.3.2; không chạy compose down/xóa volume.
- Lần `mvnw.cmd -Dit.test=WalletFlowIT verify` sau: 10 unit/smoke PASS; WalletFlowIT15 có0 failure và2 error do stubbing Mockito qua proxy MANDATORY (một test lỗi, một test kế tiếp bị unfinished stubbing). Sửa test lấy ultimate target spy, giữ transaction production. Log `backend_app/target/t05-wallet-verify-ready.log`.
- Đã thêm probe unique collision của common idempotency với hai transaction thật, đọc replay sau rollback.

## Kết quả cuối đã chạy

Tại backend_app, `mvnw.cmd verify`: exit0/BUILD SUCCESS, log `target/t05-verify-final.log`, thời gian1phút27giây trên máy hiện tại. Báo cáo Surefire/Failsafe xác nhận:

| Suite | Tests | Failures/errors/skipped |
|---|---:|---|
| AuthRateLimiterTest | 5 | 0/0/0 |
| AuthConfigTest | 1 | 0/0/0 |
| IdentityServiceApplicationTests | 4 | 0/0/0 |
| AuthFlowIT | 13 | 0/0/0 |
| DatabaseMigrationIT | 33 | 0/0/0 |
| WalletFlowIT | 16 | 0/0/0 |
| Tổng | 72 | 0/0/0 |

WalletFlowIT kiểm tra HTTP thật trên random port/MySQL Testcontainers: WAL01/02, OWN01(ví), IDEM01/02/03, hai rename cùng version, common reservation collision rollback rồi replay, close chờ writer giữ khóa ví và thấy số dư mới commit. Kiểm tra schema/source seed/active filter, tiền string/range/enum/unknown/duplicate JSON, Unicode80/81codepoints, strict version/path/query, immutable fields, closed history/list và /me flag.

Formula fixture nhiều INCOME/EXPENSE/deleted/transfers/goal entries trả balance1330,allocated450,available880; không nhân join. Có probe tổng tới19chữ số, overflow và âm từ ghi SQL ngoài service bị500 an toàn. Đây là fixture chỉ đọc, không triển khai API T06–T08.

Tại documents/backend/contracts:

- `npm.cmd run generate` rồi `npm.cmd run check`: exit0/PASS. OpenAPI30operations/66schemas;583 lượt validation hợp lệ,27 payload sai bị từ chối; regenerated types khớp/TypeScript strict PASS.
- `npm.cmd run check:wallet-runtime`: PASS128 response HTTP đủ6 operation T05, không chứa response login/register hoặc bearer headers.
- `npm.cmd run check:auth-runtime`: PASS113 response HTTP đã che token đủ5 operation T04.
- So JSON trước/sau: lần đầu chỉ6 x-implementation-status đổi; sau đó đồng bộ description của info/tag cho đúng trạng thái đã triển khai. Bỏ description/x-implementation-status thì mọi node semantic còn lại bằng nhau. Bằng chứng/canonicalSHA256 ở `backend_app/target/t05-frozen-shape-check.txt`. Không thay contract version/request/response/security/status.

Sau cập nhật implementation metadata: `mvnw.cmd -Dtest=IdentityServiceApplicationTests package` PASS4 smoke/0 lỗi/0skip, JAR repackage thành công. Log target/t05-swagger-package.log. Đây là kiểm tra lại Swagger/source spec sau cập nhật tài liệu, không cộng4 lần chạy lại thành test mới. python documents/backend/validate_docs.py PASS26 Markdown/links/UTF8/POM/fixtures.

Sau chỉnh description hiển thị cuối cùng: `mvnw.cmd -DskipTests package` PASS để cập nhật resource trong JAR (log target/t05-package-docs.log), không tính đây là lượt chạy test. Kiểm tra ZIP/JAR offline xác nhận openapi.json đóng gói bằng đúng source và không chứa application-test.properties.

Các file target/log/report là artifact cục bộ, có thể được tạo lại bằng lệnh trên; tài liệu này giữ kết quả lịch sử kể cả sau clean.

## Giới hạn

Mọi dữ liệu kiểm thử nằm trong MySQL Testcontainers riêng; không nạp .env/ghi tài khoản hoặc ví demo vào DB dev. Chưa tự click Swagger, chưa Android/staging/máy thứ hai, chưa benchmark tải lớn hoặc EXPLAIN dataset lớn. Test formula đọc SQL fixtures không có nghĩa API thu/chi/transfer/savings đã triển khai. Cạnh tranh chi tiền/chuyển ví/phân bổ thuộc T06–T08, chưa được xác nhận bởi T05. Giới hạn 50 ví chưa áp dụng.

Không có Git repository trong workspace, git status thất bại; không có diff/commit để so với baseline người dùng. Đã đọc code thực tế trước sửa, giữ main/pom/Wrapper và migrations. Secrets không được in hoặc lưu vào evidence HTTP; file T05 samples chỉ chứa response wallet/category/me/errors, không chứa auth response hay header token.
