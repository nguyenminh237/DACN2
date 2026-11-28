# Quy trình vibe coding có kiểm soát

## 1. Bắt đầu phiên mới hoặc sau rút gọn ngữ cảnh

Yêu cầu AI đọc AGENTS.md → PROJECT_CONTEXT.md → DECISIONS.md → STATE.md → task hiện tại.
Sau đó đọc code/file liên quan trong `backend_app/` (backend thực tế; không tạo lại ở `backend/`). AI phải tóm tắt: mục tiêu task, quyết định đã chốt, phần còn mở, input/output, file dự kiến sửa, kiểm tra sẽ chạy. Không bắt đầu lại task DONE nếu không có lỗi/chỉ dẫn mới.

Tài liệu là bộ nhớ bền vững nhưng không tự bảo đảm AI hiểu đúng. Phải kiểm tra STATE với filesystem, git diff và bằng chứng test; nếu mâu thuẫn thì nêu ra, không chọn theo phỏng đoán.

## Cấu trúc code bắt buộc

Trong mỗi module chức năng dùng controller/, service/, repository/, dto/request/, dto/response/, entity/, enums/ khi cần. Không sinh application/domain/infrastructure hoặc class UseCase theo cấu trúc cũ. Chỉ tạo thư mục có file sử dụng thực tế. Service điều phối giữ transaction cho nghiệp vụ liên module; không tự thêm ServiceImpl nếu không cần interface.

## 2. Vòng thực hiện một task

1. Chọn một task trong TASKS; kiểm tra dependency và DECISIONS.
2. Đọc spec, viết hoặc xác nhận ví dụ đầu vào/kết quả.
3. Lập danh sách file cần thay đổi.
4. Triển khai một lát cắt chạy xuyên suốt: request DTO → controller → service → repository/entity → response DTO.
5. Kiểm tra diff, chạy test có ý nghĩa và contract check liên quan.
6. Sửa lỗi, cập nhật docs/state/changelog.
7. Báo cáo và commit nếu đang dùng Git, rồi chuyển task kế tiếp.

Không để AI viết hết entities, tất cả controllers và toàn bộ auth trong một lần không kiểm tra. Không sửa test để hợp thức hóa nghiệp vụ sai.

## 3. Prompt khởi động

~~~text
Đọc AGENTS.md và bộ tài liệu documents/backend theo thứ tự được chỉ định.
Nêu trạng thái thực tế: đã có code gì, task nào chưa làm, quyết định nào OPEN.
Yêu cầu mới của tôi có ưu tiên hơn tài liệu cũ.
Chỉ triển khai task [Txx], không tự mở rộng phạm vi.
Trước khi sửa, tóm tắt input/output, bất biến, file sẽ đổi và kiểm tra cần chạy.
Nếu thiếu quyết định ảnh hưởng tiền, quyền hoặc contract, nêu câu hỏi và tiếp tục phần độc lập.
~~~

## 4. Prompt task mẫu: tạo khoản chi

~~~text
Task T06-A: POST /api/v1/transactions.
Đọc BUSINESS_RULES, DATABASE, API_CONTRACT, TEST_PLAN và contract OpenAPI đã freeze.
Phạm vi: transaction/controller, transaction/service, transaction/repository,
transaction/dto, transaction/entity và test liên quan; không sửa auth/user/voice.
Dùng WalletAccessService/WalletBalanceService và CategoryService qua service công khai.
Không inject repository của module khác; xem ngoại lệ query chỉ đọc trong ARCHITECTURE.md.

Input bắt buộc: walletId, type, amount, categoryCode, occurredOn, source;
note có thể null; Idempotency-Key UUID trong header.
Owner từ principal; tiền JSON là string; không ghi trực tiếp DTO thành entity.
Kiểm tra ví active, danh mục đúng type, ngày hợp lệ và available sau ghi >=0.

Nghiệm thu:
- Ví 300000, đã phân bổ 100000; chi 50000 → balance 250000, available 150000.
- Chi 250000 từ trạng thái ban đầu → 409, không ghi.
- ID ví của người khác → 404.
- Hai POST đồng thời cùng key → đúng một giao dịch.
- Hai POST khác key mỗi khoản 150000 từ available 200000 → chỉ một thành công.
- Lỗi sau insert nhưng trước commit → không thay đổi số dư hoặc idempotency.

Chạy test MySQL thật qua Testcontainers. Nếu Docker không chạy, báo test chưa chạy;
không chuyển sang H2 rồi tuyên bố đã kiểm thử lock.
Kết thúc cập nhật STATE, task, contract/changelog nếu có thay đổi.
~~~

## 5. Prompt review độc lập

~~~text
Review diff của task [Txx] theo spec hiện tại.
Tập trung: ownership, lỗi tiền/số dư, transaction/lock, idempotency,
refresh token, API compatibility, query N+1 và dữ liệu nhạy cảm trong log.
Nêu lỗi kèm file/vị trí, tình huống tái hiện và tác động.
Không sửa phạm vi ngoài task; không tuyên bố pass khi chưa chạy kiểm tra.
~~~

## 6. Prompt checkpoint trước khi nghỉ/đổi phiên

~~~text
Cập nhật STATE.md bằng trạng thái thực tế:
- task đã hoàn thành và file đổi;
- quyết định mới và nguồn xác nhận;
- lệnh kiểm tra + kết quả;
- lỗi/phần chưa làm;
- API hoặc migration thay đổi;
- bước tiếp theo và điều kiện tiên quyết.
Cập nhật TASKS/DECISIONS/API_CHANGELOG khi cần.
Không chép secrets hoặc raw tokens vào tài liệu.
~~~

## 7. Quản lý thay đổi

Nếu user đổi nhiều ví thành có đa tiền tệ hoặc đổi cách tiết kiệm: dừng task phụ thuộc, ghi quyết định mới; đánh giá ảnh hưởng DB/API/test/mobile. Không vá một controller rồi để tài liệu và màn hình cũ tiếp tục sai.

Migration đã áp dụng chỉ sửa bằng migration mới. Contract freeze cần version/changelog; mobile được nhận ví dụ mới cùng thay đổi. Không tự nâng Spring Boot hoặc copy dependency mới nhất không tương thích.
