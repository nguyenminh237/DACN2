# T05 — ví và danh mục

Backend thực tế: `backend_app/`, contract v1.0.0 frozen. Chỉ triển khai T05; chưa có API thu/chi, transfer, goal hoặc report. Bằng chứng chạy ở [T05_VERIFICATION.md](T05_VERIFICATION.md).

## API đã bổ sung

| Method | Path | Vai trò |
|---|---|---|
| POST | `/api/v1/wallets` | Tạo ví, bắt buộc Idempotency-Key UUID v4 |
| GET | `/api/v1/wallets` | Danh sách ví của principal; mặc định bỏ ví đóng |
| GET | `/api/v1/wallets/{id}` | Chi tiết và số dư hiện tại |
| PATCH | `/api/v1/wallets/{id}` | Đổi tên, bắt buộc version |
| POST | `/api/v1/wallets/{id}/close` | Đóng ví có balance=allocated=0, bắt buộc version |
| GET | `/api/v1/categories` | Danh mục hệ thống active; type tùy chọn INCOME/EXPENSE |

Tất cả yêu cầu access token và session còn hiệu lực. ID của người khác trả404 giống ID không tồn tại. Không nhận owner hoặc số dư tính toán từ body. Tiền/ID trong response là chuỗi; version là JSON integer. `openingBalance` và `kind` chỉ nhập khi tạo. Không áp giới hạn 50 ví vì vẫn là đề xuất.

## Tự kiểm tra bằng Swagger

1. Mở Docker Desktop, chờ engine sẵn sàng. Tại `D:\Workspace\DACN2\backend_app`, chạy:

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start-local.ps1
   ```

   Nếu app cũ đang chạy, dừng bằng Ctrl+C ở terminal của app rồi khởi động lại để tải code mới. Giữ database/volume; T05 không có migration mới.

2. Mở `http://localhost:8080/swagger-ui/index.html`. Health trả200 `{"status":"UP"}`. Đăng ký/đăng nhập rồi **Authorize** bằng access token theo [SWAGGER_TEST.md](SWAGGER_TEST.md). Đây là tài khoản ứng dụng, khác tài khoản MySQL/Docker Desktop. Không chia sẻ response chứa token.

3. Với tài khoản mới, GET `/api/v1/me` trả `walletSetupRequired=true`. Mở nhóm **wallet**, POST `/api/v1/wallets`; tự sinh key ở terminal:

   ```powershell
   [guid]::NewGuid().ToString()
   ```

   Dán vào header Idempotency-Key, body:

   ```json
   { "name": "BIDV", "kind": "REGULAR", "openingBalance": "300000" }
   ```

   Mong đợi201, tiền/ID là chuỗi, balance=available="300000", allocated="0", closedAt=null, version=0. Gửi lại **cùng key và body**: vẫn201 và cùng id, không thêm ví. Đổi body nhưng giữ key:409 IDEMPOTENCY_KEY_REUSED. Một thao tác tạo mới phải có key mới.

4. Tạo MB Bank="500000", Tiền mặt="200000" bằng hai key mới. GET wallets trả ba ví, tổng balance=1.000.000; GET me chuyển walletSetupRequired=false. Đây là phép cộng để tự đối chiếu; endpoint overview thuộc T09. Với account cũ đã có ví, không kỳ vọng danh sách chỉ có ba ví.

5. GET detail bằng id từ response. PATCH ví với body `{"name":"BIDV mới","version":0}`:200, version tăng. Gửi lại version cũ:409 STALE_RESOURCE; GET lại trước khi sửa tiếp. Thử thêm openingBalance/kind vào PATCH:400. Tên ví trim và unique theo owner, không phân biệt hoa thường, kể cả tên ví đã đóng. Trùng tên trả409 CONCURRENT_MODIFICATION với thông báo chọn tên khác; dùng mã lỗi đã có trong contract.

6. POST close ví BIDV còn tiền với **version hiện tại**:409 WALLET_NOT_EMPTY. Tạo một ví "Ví rỗng" openingBalance="0" bằng key mới, rồi close với `{"version":0}`:200, closedAt UTC khác null, version tăng. GET wallets mặc định bỏ ví này; `?includeClosed=true` hiện cả ví đóng. Detail vẫn đọc được, không xóa lịch sử. Close lại với version hiện tại trả cùng trạng thái; version cũ vẫn bị409. Chỉ có phiên bản hiện tại mới được dùng khi đổi tên, kể cả ví đã đóng; không có API mở lại ví.

7. Nhóm **category**: GET categories trả11 danh mục active; `?type=EXPENSE` trả7, `?type=INCOME` trả4 ở database chỉ có seed chuẩn. Query sai/unknown/duplicate trả400. Đăng nhập account khác, đọc/sửa/đóng id ví account trước:404; thiếu token:401.

Nếu thao tác lâu hơn15 phút, refresh rồi Authorize lại bằng access token mới. Không dùng refresh token cũ đã rotate. Phần API task sau dù hiện trong Swagger vẫn chưa triển khai.

## Vai trò file và luồng xử lý

| File/nhóm trong src/main/java/com/rinminh/backend_app | Vai trò |
|---|---|
| wallet/controller/WalletController | Route, principal, DTO validation, header/query/path |
| wallet/dto/request/CreateWalletRequest | Validate tên/kind/số dư đầu và trim tên trước hash/lưu |
| wallet/dto/request/UpdateWalletRequest, CloseWalletRequest | Chỉ nhận tên+version hoặc version, không cho ghi đè tiền/kind |
| wallet/dto/response/WalletResponse, WalletListResponse | Response đúng frozen contract, tiền/ID string, timestamps UTC; không trả entity |
| wallet/service/WalletService | Facade tạo/replay; list/detail snapshot; rename/close transaction |
| wallet/service/WalletCreationService | Proxy transaction riêng, khóa user, tạo ví và snapshot idempotency nguyên tử |
| wallet/service/WalletAccessService | Tìm/khóa ví kèm owner, giấu resource ngoại lai |
| wallet/service/WalletBalanceService | Map response và kiểm tra bất biến/precision tiền |
| wallet/repository/WalletBalanceRepository | Một SQL tổng hợp cho tập ví, không query từng ví từ service |
| wallet/repository/WalletRepository và entity/Wallet | Query sở hữu/khóa/unique; thao tác rename/close, giữ immutable fields |
| category/controller/CategoryController, service/CategoryService, repository/CategoryRepository | Chỉ đọc danh mục active, thứ tự type/displayOrder/code |
| category/dto/response/CategoryResponse, CategoryListResponse | Chỉ xuất code/type/label trong items, không lộ metadata persistence |
| common/idempotency/entity/IdempotencyRequest, repository/IdempotencyRepository, service/IdempotencyService | Key/hash, reservation, lưu kết quả, replay/conflict sau rollback |
| common/idempotency/service/IdempotencyCollisionException | Báo facade đợi transaction lỗi rollback trước khi đọc kết quả đã commit |
| user/service/UserService và repository/UserRepository | Public method khóa user tham gia transaction của wallet; tránh inject repository liên module |
| common/util/RequestValues, VersionDeserializer | Path ID/query nghiêm ngặt và version JSON integer không ép kiểu |
| common/config/JsonConfig, SecurityConfig | Từ chối enum số; chỉ mở thêm đúng sáu operation T05 cho người đã xác thực |
| common/exception/GlobalExceptionHandler | Lỗi khóa/stale/unique tên có ApiError an toàn, không lộ SQL |

WalletFlowIT chạy HTTP/MySQL thật, thêm test rollback có lỗi được tiêm sau insert. AuthFlowIT đổi probe endpoint còn bị chặn sang transactions vì wallets nay đã triển khai. Tooling contract thêm check:wallet-runtime; OpenAPI chỉ đổi implementation metadata, types sinh lại. STATE/TASKS/DECISIONS/changelog và tài liệu hiện hành được cập nhật.

## Transaction, số dư và retry

Tạo ví: transaction READ_COMMITTED → khóa user → đọc replay → reserve key → kiểm tra tên → insert ví → tính response → hoàn tất idempotency → commit. Khóa user trước insert có FK tới user tránh shared-to-exclusive lock upgrade giữa hai request tạo. Không dùng transaction riêng để commit idempotency trước ví. Nếu lỗi, cả ví và placeholder rollback.

Hash SHA256 gồm method, path và payload đã chuẩn hóa, key chuẩn hóa lowercase UUID v4, scope theo owner. JSON field order không ảnh hưởng hash; tên được trim, không lowercase vì response giữ đúng tên nhập. Retry thành công trả **snapshot gốc**, không tính lại response theo trạng thái ví đã sửa sau đó. Common service phát hiện unique conflict; facade đọc bản ghi đã commit chỉ sau khi transaction lỗi rollback. Không có TTL tự xóa key trong MVP. Lỗi/validation không được cache thành thành công.

Đổi tên/đóng: READ_COMMITTED, khóa ví thuộc owner, kiểm version, kiểm tra rồi flush. Deadlock/lock timeout rollback và409 CONCURRENT_MODIFICATION; không tự retry vô hạn. Version stale trả409 STALE_RESOURCE. GET list/detail dùng read-only REPEATABLE_READ để metadata và số dư cùng snapshot. List theo id tăng, không phân trang theo v1.

Balance = opening + income − expense + transferIn − transferOut; allocated = ALLOCATE − RELEASE; available = balance − allocated. Các SUM riêng tránh nhân dòng, bỏ thu/chi deleted_at khác null. Goal entries xác định ví qua savings_goals; không bỏ lịch sử chỉ vì goal archived. T05 chỉ đọc các bảng này để số dư/close đúng; chưa mở API ghi các nghiệp vụ tương ứng. Dữ liệu ledger bị sửa trực tiếp làm số dư âm/overflow sẽ bị500 INTERNAL_ERROR, không trả số dư giả hợp lệ. Kiểm thử formula dùng SQL fixture riêng trong container.

## Điểm dừng

Chỉ T05. Chưa tự tạo ví demo hoặc thay dữ liệu trên volume dev; người dùng tự chạy các bước Swagger ở trên. Chưa xác nhận trên Android, staging, máy thứ hai hoặc benchmark nhiều ví. Xem kết quả chạy thực tế và giới hạn chi tiết trong [T05_VERIFICATION.md](T05_VERIFICATION.md).
