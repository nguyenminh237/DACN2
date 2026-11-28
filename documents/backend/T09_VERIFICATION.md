# T09 — Bằng chứng và giới hạn kiểm thử

Ngày28/11/2026, backend `backend_app/`. Java21.0.8/Boot3.2.3/Wrapper3.9.16, MySQL8.0.36 Testcontainers biệt lập, Docker28.3.2. Không nạp .env/reset/ghi fixture lên volume dev. Không Git repository nên git status thất bại; không có diff/commit hoặc bằng chứng riêng file nào do người dùng sửa trước phiên.

## Backend

Từ `backend_app/`:

```powershell
.\mvnw.cmd '-Dit.test=ReportFlowIT' verify
.\mvnw.cmd verify
```

Lượt chọn đầu thất bại:10unit/smoke PASS nhưng15ReportFlowIT errors ở setup trước khi chạy các case. Nguyên nhân generic `AopTestUtils.getUltimateTargetObject` được Mockito varargs reset suy thành Object[], gây ClassCastException. Đã khai báo target kiểu ReportRepository rồi reset, không đổi/nới nghiệp vụ. Log target/t09-report-verify.log giữ lại.

Lượt chọn chạy lại sau sửa và thêm2case update/delete + other-owner: BUILD SUCCESS10unit/smoke+17ReportFlowIT,0failures/errors/skipped,2phút02giây; ReportFlowIT91.94giây phần lớn gồm fixture10k insert auto-commit. Log target/t09-report-verify-retry.log. Sau đó fixture setup được nạp bằng TransactionTemplate test-only để tránh10k commit; không tính thời gian nạp fixture là thời gian API.

Checker runtime đầu tiên phát hiện bộ lưu samples của ReportFlowIT chưa chuẩn hóa `/goals/<id>/entries` thành `/goals/{id}/entries`, nên không tìm được operation. Đã sửa normalizer trong test; không sửa/nới schema hoặc response runtime. Sau full verify, chạy lại riêng ReportFlowIT để tái tạo bằng chứng từ HTTP thực, không sửa JSON bằng tay; log target/t09-evidence-verify.log. Không coi checker đầu là PASS.

Full verify cuối BUILD SUCCESS176tests=10unit/smoke+166IT,0failures/errors/skipped; ReportFlowIT17. Runtime report153samples đủ2operation PASS; regressions saving344/transfer252/transaction239/wallet128/auth113 PASS1.1.0. HTTP fixture10k overview47.88ms/monthly30.79ms, NamedJDBCreads3/2; không p95/SLA. Kết quả chi tiết trong [STATE.md](STATE.md). Báo cáo XML tại target/surefire-reports/failsafe-reports, log target/t09-verify-final.log. Không dùng skip test để tuyên bố hoàn thành.

## Coverage ReportFlowIT17

- Account chưa có ví/tháng trống trả0/list rỗng; đủ field và nullability.
- Bộ3ví opening1triệu, transactions/cross-month/transfer/nhiều goal entries: totals1070000/allocated120000/available950000; income/expense tháng11=100000/100000; FOOD70000=70%, TRANSPORT30000=30%. Không nhân tổng do JOIN, không cộng goal vào tài sản.
- Current balance không phụ thuộc month; recent5thu/chi toàn lịch sử theo lựa chọn user, occurredOn DESC,id DESC numeric, không deleted; labels/source/note/UTC và category inactive.
- Ví đóng vẫn đọc lịch sử/tổng; owner/filter foreign/missing404/auth401; other-owner rows không tác động bất cứ field nào.
- Biên tháng/ngày đầu/cuối/29-2/năm mới, occurredOn không phải createdAt UTC; YYYY-MM strict/unknown/duplicate/range wallet IDs; không tự giới hạn report về tháng hiện tại.
- Percentage HALF_UP2/zero denominator/tie order, response19digits/negative net; tổng vượt19digits trả500an toàn, không SQL/stack/rejected value.
- PATCH đổi amount/category/wallet/tháng rồi DELETE thu/chi qua HTTP: report/current/recent cập nhật, không cache total sai.
- Snapshot overview: chặn giữa query, request khác commit income/renamewallet, response đầu giữ toàn bộ số dư/summary/recent/labels cũ; request sau thấy mới.
- Snapshot monthly: chặn sauSUM, request khác commit expense, breakdown response đầu vẫn khớpSUM/tỷ lệ cũ; request sau thấy mới. Dùng latch/two HTTP requests/transaction thật, không mock DB results.
- 10.000 transaction/10wallet fixture: sums5000/5000/net0, recent5; Named JDBC calls không tăng so với1wallet0transaction. Ghi HTTP duration và EXPLAIN của SQL thực đã chạy vào target/t09-query-evidence.json.

## Query/index review

Overview có3 Named JDBC đọc (wallet balances, month SUM, recent JOIN labels); thêm1JPA list-wallet SELECT và auth session reads không nằm trong bộ đếm Named JDBC. Monthly có2 Named JDBC đọc SUM/GROUP BY; filterwallet thêm1owner lookup qua JPA. Không đọc lại từng wallet/transaction/category theo item.

Index hiện có: wallets owner/name; transactions `(wallet_id,deleted_at,occurred_on,id)` và `(wallet_id,category_code,occurred_on)`; transfers source/date và destination/date; goal_entries(goal_id,id), savings_goals(wallet_id,id). Predicate tháng dùng trực tiếp khoảng ngày. EXPLAIN fixture cho thấy balance subquery dùng transactions_wallet_deleted_date, transfer source/destination indexes, JOIN label/owner dùngPRIMARY; aggregate toàn bộowner/recent/category có thể ALL/temporary/filesort vì fixture một owner có phần lớn row trong cùng tháng. `rows` trong EXPLAIN là ước lượng optimizer, không số row thực đã count10000.

Giữ index hiện có, không migration mới: phép đo local đơn lẻ chưa đủ chứng minh cần index bổ sung hoặc SLA production. Test không đặt ngưỡng latency giả. Chưa EXPLAIN ANALYZE/benchmark nhiều owner, nhiều tháng/production distributions/cache/percentiles/load hoặc stress test. Các subquery SUM theo ví vẫn có chi phí theo dữ liệu dù số round-trip cố định; không tuyên bố O(1).

## Contract/tooling

Từ `documents/backend/contracts/`:

```powershell
npm.cmd run generate
npm.cmd run check
npm.cmd run check:report-runtime
npm.cmd run check:saving-runtime
npm.cmd run check:transfer-runtime
npm.cmd run check:transaction-runtime
npm.cmd run check:wallet-runtime
npm.cmd run check:auth-runtime
```

Contract giữ1.1.0/31operation/66schemas;2statuses implemented-t09/mô tả được cập nhật, chỉ voice planned. Validator compatibility vẫn bảo vệ structural shape1.0.0, bỏ descriptions/x-implementation-status khi so vì metadata triển khai thay đổi. Bản snapshot1.0.0 không sửa. T09 còn so với toàn bộ1.1.0 trước sửa để bảo vệ restoreGoal và các shape mới. Không thêm/thay request/response/path/status/security/schema/version. Generated types chỉ comments metadata đổi.

`python documents/backend/validate_docs.py` chỉ kiểm Markdown/link/UTF8/POM/fixtures, không thay thế Maven/OpenAPI/TypeScript/MySQL. ZIP kiểm spec trong JAR bằng source và không application-test.properties; không nghĩa là app dev đã restart.

## Chưa kiểm chứng

Chưa click Swagger, Android/staging/máy thứ hai, tự ghi demo lên volume dev hoặc provider voice. Chưa benchmark production/multi-replica/crash DB, không chứng minh mọi lịch xen kẽ. D15 staging/deadline và audio T10 còn OPEN. Không thay Boot/Java/MySQL/pom/.env/helper/Compose/migrations hoặc writer tiền. T09 chỉ đọc, không row locks/cache/bảng report mới. Dừng sau T09; tự chạy theo [T09_REPORTS.md](T09_REPORTS.md).
