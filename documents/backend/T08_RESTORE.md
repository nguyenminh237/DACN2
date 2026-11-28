# Khôi phục mục tiêu đã lưu trữ — 28/11/2026

Người dùng xác nhận bổ sung khôi phục sau khi gặp goal đã archive không ghi entry được. Đây là phần mở rộng T08, không triển khai T09. Contract **1.1.0** bổ sung một operation tương thích: `POST /api/v1/goals/{id}/restore`. Bản frozen1.0.0 giữ tại [snapshot](contracts/releases/openapi-1.0.0.json); validator đối chiếu mọi operation/components/security cũ giữ nguyên. Tổng31operation:28implemented,3planned.

## Quy tắc

- JWT/principal sở hữu goal và ví SAVINGS, ví còn hoạt động. Foreign/missing404; ví đóng409 CONCURRENT_MODIFICATION; thiếu token401.
- Body bắt buộc chỉ có `version` nguyên không âm, dùng giá trị GET mới nhất; không cần Idempotency-Key. Stale409 STALE_RESOURCE, tải lại trước khi thao tác tiếp.
- Khôi phục đặt archivedAt=null; giữ nguyên id/wallet/name/target/deadline/lịch sử và tiền. Không tạo goal mới, không chép entry hoặc tự ALLOCATE lại tiền đã RELEASE. Version tăng khi thực sự đổi trạng thái.
- Goal quá hạn vẫn khôi phục được, trạng thái tính động OVERDUE nếu chưa đạt target; không tự sửa deadline.
- Gọi trên goal đang hoạt động với version hiện tại là no-op200, không tăng version. Retry version cũ sau lần restore thành công vẫn409; GET lại để phân biệt đã thành công.
- Một transaction READ_COMMITTED khóa wallet trước goal, giống các writer T08. Vì không có entry hoặc thay đổi balance nên không migration hoặc schema tiền mới.

## Test bằng Swagger

1. Khởi động lại app để nạp endpoint/spec mới:

```powershell
cd D:\Workspace\DACN2\backend_app
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1 -Port 8081
```

2. Health http://localhost:8081/actuator/health trả200/UP. Mở http://localhost:8081/swagger-ui/index.html, login và Authorize bằng accessToken. Swagger hiển thị contract1.1.0.
3. GET `/api/v1/goals?includeArchived=true`, chọn goal có archivedAt khác null. GET `/api/v1/goals/{id}` lấy version, ví dụ1.
4. POST `/api/v1/goals/{id}/restore`, điền đúng goal id và body:

```json
{
  "version": 1
}
```

5. Mong đợi200 GoalResponse, cùng id/walletId, archivedAt=null, version=2 trong ví dụ. CurrentAmount vẫn0 sau archive hợp lệ; không lấy lại phần tiền đã RELEASE. GET `/api/v1/goals` thấy goal trở lại. GET entries vẫn đủ lịch sử cũ.
6. Có thể ALLOCATE bằng POST entries, dùng key mới, còn đủ available như T08. Lệnh này mới dành tiền vào goal.
7. Gửi restore với version1 cũ →409 STALE_RESOURCE. GET lại rồi dùng version2 hiện tại trên goal đang hoạt động →200 no-op. Nếu wallet đã đóng, restore409; hiện không có mở lại ví hoặc đổi wallet của goal, cần tạo goal ở ví SAVINGS hoạt động khác.

## File thay đổi và kiểm tra

Java: RestoreGoalRequest validate version; GoalController route; GoalWriteService.restore giữ transaction/locks/version; SavingsGoal.restore xóa archivedAt; SecurityConfig cho đúng route có JWT. SavingFlowIT thêm6 test: lifecycle/history/tiền/allocate sau restore/no-op/stale; deadline quá hạn; owner/auth/closed wallet; strict body/query; restore đồng thời; restore-vs-allocation. Các IT khác chỉ cập nhật evidence contractVersion1.1.0 để chạy lại hồi quy.

Contract: openapi.json thêm restoreGoal dùng VersionInput/GoalResponse cũ, không schema mới; sinh lại openapi.generated.ts; package/lock/examples version1.1.0; validator compatibility và TS request type; runtime checker yêu cầu đủ8 saving operation. Bản1.0.0 được giữ nguyên trong releases. Tài liệu cập nhật STATE/TASKS/DECISIONS/API_CHANGELOG/API_CONTRACT/BUSINESS_RULES/hướng dẫn/mobile.

Bằng chứng28/11/2026: `mvnw.cmd verify` BUILD SUCCESS159tests (37SavingFlowIT),0failures/errors/skipped,2phút56giây; log backend_app/target/t08-restore-verify.log. XML tổng159 khớp. `npm.cmd run generate/check` PASS31operations/66schemas/606validations/27invalid rejected, compatibility1.0.0/generated types/tsc; runtime345saving samples đủ8operation +253transfer/activity/239transaction/128wallet/113auth đều PASS1.1.0. ZIP/JAR spec bằng source, không test config. `python documents/backend/validate_docs.py` PASS33Markdown/link/UTF8/template/fixtures. Một lượt npm check nhầm thư mục root thiếu package.json; chạy đúng contracts PASS. Không build/test thất bại. Không Git repo nên không có diff/commit.

Giới hạn hiện hành xem checkpoint khôi phục trong [STATE.md](STATE.md). Chưa tự ghi trên volume dev, chưa click Swagger/Android/staging; chưa benchmark/multi-replica/crash DB. Hướng dẫn trên để người dùng tự kiểm tra. Không tự chuyển T09.
