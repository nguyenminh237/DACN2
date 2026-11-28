# Bàn giao cho người làm React Native

WorkflowGitHub: clone https://github.com/nguyenminh237/DACN2 rồi làm theo [GITHUB_HANDOFF.md](GITHUB_HANDOFF.md). Có thể chạy backend/MySQL ngay trên máy frontend, không phụ thuộc laptop backend/LAN hoặc hostingtrảphí. Mỗi máy có.env/database/account riêng; không copysecret từ người khác. Trạng thái push thực tại STATE.md.

Checkpoint28/11/2026: **T11 IN_PROGRESS**, backend local/đóng góiDocker đã kiểm chứng215tests và63HTTPresponses phủ31operation, contract1.1.0. Chưa cóURLstaging và người dùng xác nhận chưa cóAndroid sẵn. Đây là trạng thái hiện hành, thay các ghi chú T04–T10 cũ về endpoint planned.

## Trạng thái hiện tại

Auth/profile, ví/danh mục, thu/chi CRUD, transfer/activity, goal/entries/archive/restore và overview/monthly đã triển khai. Voice cóstub(default503) hoặc GroqSTT+LLM khi cấu hìnhkey ởbackend; phiên kiểm chứng dùngstub/HTTPprovidergiả, chưa xác nhậnGroqCloud/recorder thật. Không đưa APIkey sangmobile.

Bạn backend vẫn chạy start-local.ps1 -Port8081 như trước. DemoDocker riêng mặc định8082; URL trênmáyhost làlocalhost, AndroidEmulator dùng10.0.2.2, điệnthoạithật dùngIPLAN với cấu hìnhbind/firewall phù hợp. Chưa cóURLHTTPS để điền thay. Hướng dẫn từngbước, tài khoản demo và checklist tại [T11_HANDOFF.md](T11_HANDOFF.md), bằng chứng tại [T11_VERIFICATION.md](T11_VERIFICATION.md).

Contract ở [openapi.json](contracts/openapi.json); types ở openapi.generated.ts/mobile-contracts.ts. Không tự đổi schema/kiểu tiền/owner/ngày. Các quy tắc client bên dưới vẫn có hiệu lực; chưa đánh dấu Android dựa trên kết quả Python/Swagger.

## Mobile cần nhận

| Thành phần | Nguồn / thời điểm |
|---|---|
| API shape và lỗi | contracts/openapi.json (1.1.0, tương thích snapshot1.0.0); API_CONTRACT.md giải thích |
| TypeScript DTO | contracts/openapi.generated.ts chứa components/paths/operations; mobile-contracts.ts xuất alias từ types sinh, không tự định nghĩa lại DTO |
| Dữ liệu mock | contracts/examples.json, các ID giả lập |
| Base URL dev/staging | Backend điền sau triển khai, không ghi URL giả thành thật |
| Auth lifecycle | AUTH.md và TokenResponse |
| Bộ request smoke | backend_app/backend.postman_collection.json:31requests, credential/token rỗng; chạy từng request, không Runner toàn bộ |
| Dữ liệu demo hai user | tools/demo_smoke.py tạo2user quaAPI; credential chỉ ở target/t11-demo/<run>/credentials.json, không chia sẻ |
| Thay đổi API | API_CHANGELOG.md |

## Mapping màn hình → API

Header response chuẩn là X-Trace-Id (giữ theo T01 và xác nhận của người dùng tại T02). Request POST tạo có note có thể bỏ qua hoặc null; PATCH transaction bắt buộc note, null để xóa. Không gửi source khi PATCH, walletId khi sửa goal hoặc tạo entry. Chi tiết regenerate/typecheck và ví dụ import ở [contracts/README.md](contracts/README.md).

- Đăng ký/đăng nhập: /auth/register, /auth/login, /me.
- Quản lý ví: /wallets; phải bổ sung UI nhiều ví vì ảnh cũ mới có một ví.
- Tổng quan: /overview?month=YYYY-MM; có tổng và breakdown ví.
- Form thu/chi: /categories và /wallets; bắt buộc chọn walletId.
- Lịch sử: /transactions với filter ví/ngày/type/category và pagination.
- Sửa/xóa: giữ version của bản vừa đọc; lỗi STALE_RESOURCE tải lại, không tự ghi đè.
- Chuyển ví: form chọn nguồn/đích/số tiền, /transfers; không dùng hai POST thu/chi.
- Tiết kiệm: chọn ví SAVINGS khi tạo goal, walletId bất biến. Phân bổ/rút luôn dùng ví gắn goal; không có dropdown đổi ví ở form entry.
- Voice: /voice/parse → sửa bản nháp → /transactions cho INCOME/EXPENSE hoặc /transfers cho TRANSFER. UNKNOWN phải được sửa, không thể ghi sổ; không lưu ngay khi READY.
- Lịch sử tổng hợp: /activities để xem INCOME/EXPENSE/TRANSFER trong một danh sách; record transfer chỉ xuất hiện một lần.

## Quy tắc client

- Với ví nhãn “TK tiết kiệm”, hiển thị số dư ví, tổng đang phân bổ và phần chưa phân bổ. Mỗi mục tiêu hiển thị currentAmount / targetAmount và tiến độ currentAmount ÷ targetAmount × 100. Ví dụ ví 1.000.000; Khẩn cấp 200.000 / 500.000 (40%); Laptop 400.000 / 20.000.000 (2%); còn 400.000 chưa phân bổ.
- Người dùng điều chỉnh từng mục tiêu bằng thêm/giảm phân bổ. Không tự chia số dư; không dùng số dư ví làm currentAmount của mọi mục tiêu. ALLOCATE/RELEASE gửi amount là phần tăng/giảm, không phải số tổng mới: từ 400.000 lên 700.000 thì gửi ALLOCATE 300.000. Giảm phân bổ chỉ trả về phần chưa phân bổ trong cùng ví.

- Cấu hình API_BASE_URL ngoài code. Android emulator thường dùng 10.0.2.2 để tới host; máy thật dùng IP LAN của máy backend hoặc HTTPS staging. localhost trên điện thoại không phải laptop.
- Cổng đề xuất backend 8080; MySQL không cần mở cho điện thoại.
- Dev HTTP chỉ cấu hình cho debug nếu Android yêu cầu; staging dùng HTTPS.
- Token lưu secure storage (Keychain/Keystore qua thư viện phù hợp); không AsyncStorage/log.
- 401 TOKEN_EXPIRED → single-flight refresh → retry request ban đầu một lần. SESSION_REVOKED/REFRESH_REUSE_DETECTED → xóa token, về đăng nhập.
- Không retry mọi 401 và không chạy vòng refresh vô hạn.
- Giữ Idempotency-Key cho cùng thao tác tạo khi retry sau timeout. Tạo key mới khi người dùng sửa payload hoặc chủ động tạo giao dịch mới.
- Không tự retry refresh khi chưa biết kết quả; xem AUTH.md.
- Disable submit lúc đang gửi nhưng vẫn phải dựa vào idempotency backend.
- Money là string nguyên; format hiển thị riêng. Không cộng tổng tiền bằng Number; dùng tổng backend hoặc thư viện số chính xác/BigInt phù hợp runtime.
- Date YYYY-MM-DD là ngày lịch; không parse tùy tiện thành UTC timestamp rồi lệch ngày.
- Map fieldErrors về field; branch theo code ổn định, dùng message để hiển thị.
- Sau write thành công, invalidate/refetch wallet, overview, transaction list và goal liên quan; không giả định chỉ một màn hình đổi.
- Khi reload và timeout, không tự tạo request mới khác key nếu chưa biết thao tác trước thành công hay chưa.

## Checklist nghiệm thu từ Android/staging

- [ ] Checkout sạch chạy bằng README, Docker Compose và Maven Wrapper.
- [x] OpenAPI1.1.0/types validate;63backendHTTPresponses phủ31operation đã khớp schema. Đây chưa là kiểm chứng Android.
- [ ] Register/login/refresh/logout chạy từ app Android.
- [ ] User A không đọc/ghi dữ liệu B.
- [ ] Tạo BIDV/MB/Tiền mặt và tổng 1.000.000 đúng.
- [ ] Khoản chi vượt available của ví bị chặn.
- [ ] Retry không nhân bản giao dịch/chuyển tiền/phân bổ.
- [ ] Demo voice hoặc stub được ghi nhãn đúng.
- [ ] Có URL staging thực, owner vận hành, cách reset demo và danh sách lỗi còn biết.
- [ ] Không gửi secrets qua README/ảnh chụp/log.

Voice: multipart WAV PCM16mono16kHz/<=30giây/10MiB; walletId hintoptional, không query/userId. Chọnstub trả503, groq gọi STT→LLM khi cókey backend. Chưa GroqCloud/audio/Android thật. Không nhậnM4A/MP3 trong backend; frontend phải cấu hình/chuyểnWAV. NEEDS_INPUT cho sửa, READY vẫn cần confirm qua transactions(source=VOICE)/transfers với key mới; không tự ghi tiền. Xem T10_GROQ.md và T11_HANDOFF.md.
