# Bằng chứng kiểm tra T07 — 27/11/2026

Chỉ transfer/list/activity theo [T07_TRANSFERS.md](T07_TRANSFERS.md). Giữ Boot3.2.3/Java21/MySQL8.0.36/V1–V4/frozen1.0.0; không đọc .env hoặc ghi fixture vào dev volume. Không sửa helper port đã hỗ trợ người dùng.

## Đã chạy

- Đọc AGENTS → PROJECT_CONTEXT → DECISIONS → STATE → TASKS, business/database/architecture/API/test plan, schema frozen và source T06. Git status thất bại vì workspace không có Git repository; không có diff/commit để so baseline ngoài phiên.
- Compile `mvnw.cmd -q -DskipTests compile` PASS, target/t07-compile.log. Không tính compile là test.
- Trước lượt IT, docker info xác nhận daemon28.3.2 sẵn sàng. Không reset/xóa volume. MySQL IT dùng image8.0.36 trong container riêng.
- `mvnw.cmd -Dit.test=TransferActivityIT verify`: BUILD SUCCESS,10 unit/smoke +24 IT,0 failures/errors/skipped; target/t07-transfer-verify.log. Đây là lượt chọn T07, chưa bao gồm toàn bộ IT hồi quy.
- Sau lượt đầu bổ sung test input tối đa15chữ số chuyển đủ tiền không làm tròn; test này PASS trong full suite.
- npm generate/check PASS: OpenAPI30operations/66schemas,583 validation hợp lệ/27 payload sai bị từ chối, generated types khớp/tsc. check:transfer-runtime đầu PASS249 samples từ lượt24IT, đủ3 operation và invariant kind=record.type trong transaction activities.
- So JSON trước/sau bỏ description/x-implementation-status: mọi node semantic khác bằng source T06. Chỉ3 operation chuyển planned→implemented-t07; info/tag/error descriptions đồng bộ. Evidence/canonicalSHA256 target/t07-frozen-shape-check.txt. Không đổi shape/version/status/security contract.

## Kết quả full suite — PASS122 tests

`mvnw.cmd verify`: exit0/BUILD SUCCESS,2phút14giây trên máy hiện tại, log `backend_app/target/t07-verify-final.log`. Surefire10 +Failsafe112,0 failures/errors/skipped. Tổng từ XML:

| Suite | Tests | Failures/errors/skipped |
|---|---:|---|
| AuthRateLimiterTest | 5 | 0/0/0 |
| AuthConfigTest | 1 | 0/0/0 |
| IdentityServiceApplicationTests | 4 | 0/0/0 |
| AuthFlowIT | 13 | 0/0/0 |
| DatabaseMigrationIT | 33 | 0/0/0 |
| TransactionFlowIT | 25 | 0/0/0 |
| WalletFlowIT | 16 | 0/0/0 |
| TransferActivityIT | 25 | 0/0/0 |
| Tổng | 122 | 0/0/0 |

Runtime checks sau full verify: **254 samples T07** đủ3 operation +kind/type invariant PASS; **239 T06**, **128 wallet**, **113 auth** PASS. Mẫu T07 tại target/t07-http-examples.json, không auth responses/bearer headers. Số mẫu là số response, không phải số test độc lập.

ZIP/JAR kiểm tra offline PASS: `META-INF/resources/openapi.json` bằng source frozen hiện hành; không có application-test.properties trong runtime JAR. Không có lượt Maven test thất bại trong triển khai T07; compiler/test/contract checks không dùng skip để kết luận hoàn thành. Các giới hạn bên dưới vẫn chưa được kiểm chứng.

`python documents/backend/validate_docs.py` sau cập nhật docs PASS30 Markdown/relative links/UTF8/POM/fixtures, không thay thế tests backend/contract.

## Hành vi được kiểm tra

Transfer100k MB500k→BIDV300k, cash200k: thành400k/400k/200k, tổng1triệu; không tạo transaction INCOME/EXPENSE. Source allocated giữ nguyên và không được chuyển phần dành riêng. Owner404, closed409, distinct wallets/input money/ID/key/unknown/duplicate JSON, note255/256Unicode, ngày lịch/1900/tương lai/local Vietnam so với UTC.

Idempotency retry/reordered fields/null note/uppercase UUID, owner/path scope, same key cùng payload song song1row/2response201, khác payload1success/1conflict. Injected failure sau insert rollback transfer/key và cả hai số dư; retry cùng key thành công. Reverse transfer ghi row mới; append-only endpoints vẫn deny.

MySQL concurrency dùng barrier/hai HTTP request thật: transfers cạnh tranh available, transfer vs expense, A→B/B→A, close destination vs transfer. Deadline test giới hạn chờ; không chứng minh deadlock bằng hai thao tác trong một connection.

List filters from/to inclusive/either wallet endpoint/paging/date+numericID sort. Timeline gộp live transactions/transfers, bỏ deleted/goal entries, mỗi transfer một item khi lọc nguồn/đích. Tied timestamps, overlapping transaction/transfer IDs và numeric IDs10/2 bảo vệ đủ4sort keys/không mất hoặc lặp item qua page. Both-owner SQL predicates loại fixture sai owner khỏi cả hai tài khoản. Không trả JPA entity/Spring Page.

## Giới hạn chưa chạy

- Chưa app/fixture T07 trên volume dev, click browser, Android/staging/máy thứ hai hoặc benchmark/EXPLAIN dataset lớn/multi-replica.
- Chưa fault injection crash DB/process ngay tại commit. Lỗi sau insert được tiêm bằng spy trước complete idempotency; transaction vẫn là Spring/MySQL thật, không stub datasource.
- Không có API T08 goal/entries hoặc T09 overview/monthly để kiểm report thực tế; fixture allocation chỉ bảo vệ invariant T07 và exclusion khỏi timeline. T07 không tự làm các module này.
- Không có Git diff do chưa là repository; không đổi code người dùng ngoài phần cần cho3 API và probe deny của tests. Artifact target là cục bộ, samples chỉ chứa fixture responses, không auth responses/bearer headers/secrets.

## Tự chạy lại

```powershell
cd D:\Workspace\DACN2\backend_app
.\mvnw.cmd verify
cd ..\documents\backend\contracts
npm.cmd run check
npm.cmd run check:transfer-runtime
npm.cmd run check:transaction-runtime
npm.cmd run check:wallet-runtime
npm.cmd run check:auth-runtime
cd ..\..\..
python documents/backend/validate_docs.py
```

Docker phải sẵn sàng; không dùng skip flags để kết luận verify PASS. Runtime scripts đọc evidence do IT sinh, không khởi động hoặc gọi server dev.
