# T08 — Bằng chứng và giới hạn kiểm tra

Ngày 27/11/2026. Backend `backend_app/`; Boot3.2.3, Java21.0.8, Wrapper3.9.16, Docker daemon28.3.2, MySQL8.0.36 Testcontainers biệt lập. Không nạp `.env`, không ghi/reset volume dev. Không có Git repository nên `git status --short` thất bại; không có Git diff/commit hoặc cách xác nhận riêng file nào do người dùng sửa trước phiên.

## Backend đã chạy

Từ `backend_app/`:

```powershell
.\mvnw.cmd '-Dit.test=SavingFlowIT' verify
.\mvnw.cmd verify
```

- Lượt chọn SavingFlowIT đầu: BUILD SUCCESS,10 unit/smoke+25 IT,0 failures/errors/skipped. Log `backend_app/target/t08-saving-verify.log`.
- Sau đó thêm6 case: rollback entry, same-key create/entry đồng thời, same-key khác amount, create/close race, delete income/allocation race và max15digit allocation/release.
- Full verify cuối: **BUILD SUCCESS,153 tests,0 failures,0 errors,0 skipped**,2phút36giây. Log `backend_app/target/t08-verify-final.log`. XML trong target/surefire-reports và failsafe-reports, đã cộng lại khớp153.

| Suite | Số test | Kết quả |
|---|---:|---|
| AuthRateLimiterTest | 5 | PASS |
| AuthConfigTest | 1 | PASS |
| IdentityServiceApplicationTests | 4 | PASS |
| AuthFlowIT | 13 | PASS |
| DatabaseMigrationIT | 33 | PASS |
| WalletFlowIT | 16 | PASS |
| TransactionFlowIT | 25 | PASS |
| TransferActivityIT | 25 | PASS |
| SavingFlowIT mới | 31 | PASS |

SavingFlowIT kiểm HTTP thực qua random port và MySQL thật: ví1triệu/2goals/target lớn hơn balance; allocation/release/available; COMPLETED ưu tiên OVERDUE, progress>100/HALF_UP; ngày Việt Nam/Clock; version/archive/closed wallet; owner404/auth401; JSON strict/string money/Unicode/required/null note; list/entries page/count/sort timestamp+numericID; key scope owner/path/goal, normalize name/key/null/property order, snapshot/retry sau archive; rollback sau goal/entry insert và retry. Các race dùng barrier và hai HTTP request riêng: cùng key, khác payload, allocation cạnh tranh, release cạnh tranh, allocation-vs-expense/transfer/delete-income/archive, create-vs-close, metadata stale updates. Không nới bất biến hoặc chuyển sang H2.

## Contract và HTTP shape đã chạy

Từ `documents/backend/contracts/`:

```powershell
npm.cmd run generate
npm.cmd run check
npm.cmd run check:saving-runtime
npm.cmd run check:transfer-runtime
npm.cmd run check:transaction-runtime
npm.cmd run check:wallet-runtime
npm.cmd run check:auth-runtime
```

Tất cả PASS: parser30operations/66schemas,583 valid validations/27 invalid rejected, generated types khớp và TypeScript strict/noEmit. T08 runtime **286 HTTP samples**, đủ7 operation, khớp frozen1.0.0. Hồi quy samples: transfer/activity253 (giảm1 so với T07 vì bỏ probe goals403 nay đã triển khai), transaction239, wallet128, auth113. Samples nằm `backend_app/target/t08-http-examples.json` và các t04–t07 tương ứng, không chứa auth responses hoặc bearer headers thật trong bằng chứng T08.

Semantic comparison trước/sau bỏ description/x-implementation-status: PASS, không đổi path/method/payload/status/security/schema/version. Evidence `backend_app/target/t08-frozen-shape-check.txt`. 27 operation implemented,3 planned. So byte frozen OpenAPI đóng gói trong JAR `META-INF/resources/openapi.json` với source PASS; JAR không chứa application-test.properties. Đây là kiểm ZIP cục bộ, không chứng minh server dev đã restart.

Sau sửa mô tả ApiError từ T07 thành T08, đã regenerate/check types và `mvnw.cmd -DskipTests package` PASS để đóng gói đúng mô tả cuối; đây chỉ packaging, không cộng test. Log target/t08-package-docs.log. Kiểm ZIP và frozen shape cuối PASS. Một lệnh đếm samples Python ban đầu dùng encoding mặc định Windows bị UnicodeDecodeError; đọc UTF-8 rõ ràng đã thành công, không ảnh hưởng runtime schema checks bằng Node đã PASS.

Từ root: `python documents/backend/validate_docs.py` kiểm32 Markdown/link/UTF8/template/fixtures; PASS sau cập nhật tài liệu. Script này không thay Maven/MySQL/OpenAPI/TypeScript checks.

## Lỗi trung gian đã xử lý

- Wrapper lần đầu trong sandbox không khởi động được (`Cannot index into a null array`); chạy bằng quyền môi trường phù hợp thì compiler hoạt động. Không coi lần đó là test đã chạy.
- Một lần compile trung gian thất bại vì helper `current(owner,id)` bị khai báo trùng khi chỉnh service. Đã xóa bản trùng; lượt chọn và full verify cuối compile/test thành công. Không có lần test assertion thất bại trong T08.
- Một lệnh Python sửa metadata bị lỗi quote PowerShell trước khi thực hiện; chuyển thành script cục bộ trong target, chạy thành công. Không có dữ liệu nghiệp vụ hoặc secret bị sửa.

## Chưa kiểm chứng

Chưa click Swagger UI/browser, Android/staging/máy thứ hai, hoặc tự chạy T08 trên volume dev. Chưa benchmark/EXPLAIN dataset lớn, multi-replica, crash DB giữa commit hay mọi lịch xen kẽ concurrency. Testcontainers có SQL fixture và teardown trong database biệt lập; không phải thao tác trên tài khoản của bạn. Không có overview/monthly/voice runtime; không nhận kết quả T08 là report T09 đã kiểm.

Giữ .env/Compose/pom/properties/helper/V1–V4. Giới hạn100goals/50ví không áp. D15 staging/deadline và MIME/duration T10 còn mở. Cách tự chạy/test7 API tại [T08_SAVING.md](T08_SAVING.md). **Dừng sau T08**.
