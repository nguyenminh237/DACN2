# Hướng dẫn làm việc trong DACN2

Đọc file này khi bắt đầu phiên làm việc mới hoặc sau khi ngữ cảnh bị rút gọn.

## Nguồn ngữ cảnh

1. Đọc `documents/backend/PROJECT_CONTEXT.md`.
2. Đọc `documents/backend/DECISIONS.md` để phân biệt yêu cầu đã xác nhận và đề xuất.
3. Đọc `documents/backend/STATE.md` để biết trạng thái THỰC TẾ, không suy diễn từ kế hoạch.
4. Đọc `documents/backend/TASKS.md`, rồi tài liệu chuyên môn liên quan đến task.
5. Đọc code hiện có, diff và kết quả kiểm thử trước khi tiếp tục.

Yêu cầu mới trực tiếp từ người dùng có ưu tiên hơn các file này. Khi có thay đổi, cập nhật tài liệu liên quan và ghi quyết định. Nếu chưa có câu trả lời cho một lựa chọn ảnh hưởng dữ liệu/API, chỉ làm phần không phụ thuộc; không tự coi đề xuất là xác nhận.

## Quy tắc triển khai

- Backend thực tế ở `backend_app/`, không phải `backend/`; giữ base package `com.rinminh.backend_app` và code đang có.

- Backend thực tế ở `backend_app/`, không phải `backend/`; giữ base package `com.rinminh.backend_app` và code đang có.

- Backend: Spring Boot **3.2.3**, Java **21**, Maven, MySQL qua Docker.
- Khai báo dependency trong `pom.xml`; không dùng Gradle, không chép JAR thủ công.
- Tổ chức module theo chức năng: auth, user, wallet, category, transaction, transfer, saving, report, voice. Trong mỗi module có controller, service, repository, dto/request, dto/response, entity, enums khi cần; thành phần dùng chung ở common.
- Không dùng application/domain/infrastructure, không gom controller/service/repository toàn cục và không tạo module finance lồng bên dưới base package. Xem ARCHITECTURE.md để biết service điều phối và quy tắc gọi liên module.
- MVP đã đổi thành **nhiều ví**, VND. PDF và mockup cũ còn mô tả một ví; không lấy đó làm đặc tả backend hiện tại.
- Mỗi mục tiêu gắn một ví SAVINGS; phân bổ/rút trong ví đó. TRANSFER không tính thu/chi. UNKNOWN chỉ ở bản nháp, không ghi sổ.
- API trả tiền và ID dưới dạng chuỗi. Không trả JPA entity hoặc Spring Page trực tiếp.
- Owner lấy từ authentication, không lấy từ body do mobile gửi.
- Mọi thay đổi dữ liệu tài chính phải có transaction, phân quyền, kiểm tra bất biến và kiểm thử phù hợp.
- AI chỉ trả bản nháp. Module voice không được gọi thao tác ghi dữ liệu tài chính.
- Migration đã áp dụng là bất biến; sửa schema bằng migration tiếp theo.
- Không tự đổi version Spring Boot, database engine, hợp đồng API đã bàn giao hoặc quy tắc tiền.
- Không thêm microservices, Kafka, Redis, CQRS/event sourcing khi chưa có nhu cầu được ghi nhận.

## Kết thúc mỗi task

Cập nhật STATE.md, trạng thái task, API_CHANGELOG.md nếu có thay đổi API; lưu bằng chứng kiểm thử (lệnh, kết quả, giới hạn). Nêu rõ chưa chạy khác với đã chạy thất bại. Không đánh dấu hoàn thành chỉ vì đã sinh code.
