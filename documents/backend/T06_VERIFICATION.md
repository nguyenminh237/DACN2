# Bằng chứng kiểm tra T06 — 26/11/2026

Phạm vi: backend thu/chi theo [T06_TRANSACTIONS.md](T06_TRANSACTIONS.md), không triển khai task sau. Giữ Boot3.2.3/Java21/MySQL8.0.36/migrations V1–V4/contract v1.0.0. Không đọc .env hoặc ghi dữ liệu demo vào DBdev.

## Đã chạy

- Đọc AGENTS/ngữ cảnh/task/frozen schema và source hiện có. git status --short thất bại vì workspace không là Git repository; không có Git diff để phân biệt các sửa ngoài phiên. Không tạo repository, không ghi đè main/pom/Wrapper/migrations.
- Docker info trả daemon28.3.2, không cần khởi động/reset Docker hoặc xóa volume. Maven chạy với quyền ngoài sandbox để dùng cache/Docker như các task trước.
- `mvnw.cmd -q -DskipTests compile`: PASS, log target/t06-compile.log. Đây không phải kiểm tra hành vi.
- `mvnw.cmd -Dit.test=TransactionFlowIT verify`: BUILD SUCCESS,10 unit/smoke +23 TransactionFlowIT,0 failures/errors/skipped; log target/t06-transaction-verify.log. AuthFlowIT/WalletFlowIT/DatabaseMigrationIT chưa chạy bởi lệnh chọn IT này.
- Thêm hai test cạnh tranh close/delete-expense và delete-income/create-expense sau lượt đầu; cả hai PASS ở full suite.
- `npm.cmd run generate` rồi `npm.cmd run check`: PASS (OpenAPI30operation/66schema,583 lượt hợp lệ/27 payload sai bị từ chối, regenerated types khớp/tsc). `check:transaction-runtime` ban đầu PASS228 response đủ5 operation từ lượt23IT; kết quả suite mới được ghi ở checkpoint cuối.
- So JSON trước/sau bỏ riêng description/x-implementation-status: mọi node semantic khác bằng nhau. Đúng5 operation chuyển planned→implemented-t06, version vẫn1.0.0. Evidence/canonicalSHA256 tại target/t06-frozen-shape-check.txt.

## Checkpoint cuối — PASS97 tests

`mvnw.cmd verify`: exit0/BUILD SUCCESS,1phút52giây trên máy hiện tại, log `backend_app/target/t06-verify-final.log`. Không skip. Tổng từ XML Surefire/Failsafe:

| Suite | Tests | Failures/errors/skipped |
|---|---:|---|
| AuthRateLimiterTest | 5 | 0/0/0 |
| AuthConfigTest | 1 | 0/0/0 |
| IdentityServiceApplicationTests | 4 | 0/0/0 |
| AuthFlowIT | 13 | 0/0/0 |
| DatabaseMigrationIT | 33 | 0/0/0 |
| WalletFlowIT | 16 | 0/0/0 |
| TransactionFlowIT | 25 | 0/0/0 |
| Tổng | 97 | 0/0/0 |

Surefire10 + Failsafe87. Bao gồm smoke Swagger/health/security và migration/auth/wallet hồi quy, không chỉ T06. Không có lượt test thất bại trong phiên T06; các giới hạn chưa chạy ở dưới vẫn giữ nguyên.

Sau full verify, runtime checks PASS: transaction239 response đủ5 T06 operations; wallet128 đủ6 T05; auth113 đủ5 T04. Mẫu tại target/t06-http-examples.json (và t05/t04), chỉ response fixture và không auth response/token headers trong mẫu T06. Số mẫu không phải số test độc lập; một test thực hiện nhiều request.

Kiểm tra ZIP/JAR offline PASS: `META-INF/resources/openapi.json` bằng đúng source frozen, không đóng gói application-test.properties vào runtime JAR. Không cần dùng -DskipTests để hoàn tất hoặc thay thế verify.

`python documents/backend/validate_docs.py` PASS28 Markdown/relative links/UTF8/template/fixtures sau cập nhật checkpoint, không thay thế các kiểm tra Maven/OpenAPI/TypeScript/MySQL ở trên.

## Hành vi được bảo vệ

Lifecycle expense/soft delete, income không xóa/giảm/chuyển ví khi đã chi/phân bổ, tiền/ID string/precision, owner404/auth401, labels/category active/type, query/filter/paging/sort/empty pages, source bất biến, note required nullable khi PATCH, Unicode255/256codepoints, ngày lịch nghiêm ngặt/1900/future/ngày Việt Nam khi UTC còn hôm trước, unknown/duplicate/wrongtype/required fields.

MySQL transaction/lock tests: cùng key cùng payload đúng1ledger row và hai response201 giống nhau; cùng key khác payload một201/một409; hai chi150k với available200k chỉ một thành công; stale edits, đổi ví ngược chiều không khóa ngược, recheck pointer sau writer đã đổi ví khi chờ; injected failure sau insert rollback ledger+key và retry được; business failure không chiếm key, precision overflow bị chặn trước insert.

## Chưa kiểm chứng

- Android/mobile nhập tay end-to-end của tiêu chí T06 chưa chạy; không đánh dấu Android đã đạt chỉ vì có HTTP tests/Swagger guide. Chưa staging/máy thứ hai hoặc click UI browser trong phiên.
- Chưa benchmark dataset lớn/EXPLAIN/latency, nhiều replica hoặc fault injection chết tiến trình DB giữa commit. Không cam kết thông lượng.
- Chưa triển khai/kiểm thử API transfer, allocation, reports hoặc voice. Goal/allocation trong test là fixture SQL trên container riêng để kiểm tra bất biến thu/chi, không ghi vào dev.
- Không đổi code API shape, tiền, schema hoặc version stack. Artifact target/log/HTTP samples là cục bộ có thể được tạo lại, không chứa auth responses hoặc bearer headers. Không in mật khẩu/token/secret.

## Tự chạy lại

```powershell
cd D:\Workspace\DACN2\backend_app
.\mvnw.cmd verify
cd ..\documents\backend\contracts
npm.cmd run check
npm.cmd run check:transaction-runtime
npm.cmd run check:wallet-runtime
npm.cmd run check:auth-runtime
cd ..\..\..
python documents/backend/validate_docs.py
```

Docker engine phải hoạt động. Không dùng -DskipTests để kết luận test đã pass; các runtime checks đọc response artifacts do verify sinh, không tự tạo server/ghi DBdev.
