# Biên bản review và freeze v1

Trạng thái: **1.0.0 FROZEN**, ngày 18/11/2026. Người dùng đại diện nhóm đã chọn trực tiếp: “Xác nhận bản review, freeze thành v1.0.0”. Bản được review là 1.0.0-rc.1; freeze giữ nguyên shape request/response và toàn bộ endpoint, chỉ cập nhật metadata và mô tả các đề xuất đã xác nhận.

## Nội dung đã sẵn sàng xem

- [OpenAPI](contracts/openapi.json): 30 operation, 66 schema, required/nullability, parameter/header, request/response, lỗi, Bearer và examples.
- [Types sinh](contracts/openapi.generated.ts), [aliases mobile](contracts/mobile-contracts.ts), [fixtures](contracts/examples.json), [cách kiểm tra](contracts/README.md).
- [Bằng chứng và giới hạn](T02_VERIFICATION.md); không cần khởi động database để kiểm tra contract.

## Nội dung đã xác nhận khi freeze

| Nội dung | Hợp đồng đã xác nhận | Nguồn / ảnh hưởng |
|---|---|---|
| Shape API | Giữ catalog hiện có; owner từ auth, tiền/ID string; version cho update/delete; Idempotency-Key UUID v4 cho tạo tài chính | API_CONTRACT/BUSINESS_RULES; chưa có runtime nghiệp vụ |
| Ví | openingBalance chỉ nhập lúc tạo, kind bất biến; chỉ đóng ví khi balance và allocated bằng 0, giữ lịch sử | D13 chuyển CONFIRMED theo xác nhận freeze; không có API sửa số dư đầu/hard-delete |
| Transfer | Chỉ create/list, không sửa/xóa; điều chỉnh bằng chuyển ngược; list occurredOn DESC, id DESC | Append-only và sort được xác nhận trực tiếp trong câu hỏi freeze |
| note | Create cho phép bỏ qua hoặc null; PATCH transaction phải có note (null xóa), response luôn có note | BUSINESS_RULES và API_CONTRACT; types tham chiếu cũ từng bắt note cả create |
| Voice | Chỉ draft; UNKNOWN không READY, READY có đủ field và missingFields rỗng; tối đa file 10 MiB/request 11 MiB | D16 và config T01; MIME/duration vẫn để OPEN T10, chưa cam kết nhận mọi audio |

X-Trace-Id đã được người dùng xác nhận theo code T01; không cần chọn lại. Các ngưỡng TTL/rate-limit là cấu hình sẽ kiểm thử ở T04, không đóng đinh giá trị trong schema. Giới hạn số ví/goals vẫn là đề xuất, chưa áp maxItems làm cam kết API. D15 staging/deadline vẫn OPEN.

## Kết quả freeze

Đã cập nhật info.version/package/lockfile/fixture metadata thành 1.0.0, release-status=frozen và x-freeze-approval ghi nguồn xác nhận. Types được sinh lại và check được chạy lại; DECISIONS/API_CHANGELOG/STATE/TASKS ghi T02 DONE. Không thay code nghiệp vụ hoặc schema DB.

Các ràng buộc schema đã kiểm tra không có nghĩa là API đang chạy. Mobile dùng v1 để mock; thay đổi contract sau freeze phải được review, ghi version và changelog. MIME/duration audio vẫn OPEN tại T10 như người dùng đã chấp thuận; không tự mở rộng phạm vi chấp nhận audio.
