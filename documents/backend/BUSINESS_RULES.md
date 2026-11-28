# Quy tắc nghiệp vụ — bản dự thảo triển khai

D06/D07/D16 đã được người dùng xác nhận ngày 15/11/2026. Các chi tiết kỹ thuật còn ở trạng thái PROPOSED trong DECISIONS.md; không phải tính năng đã lập trình.

## 1. Tiền, ngày và ownership

- Tất cả ví dùng VND. Giao dịch có amount dương; type quyết định cộng/trừ.
- Input tiền: chuỗi chữ số không dấu chấm/phẩy/khoảng trắng/ký hiệu; regex `^(0|[1-9][0-9]{0,14})$`. Giới hạn mỗi số tiền nhập ≤ 999.999.999.999.999 VND. Giao dịch/phân bổ/chuyển > 0; số dư đầu ≥ 0.
- Database DECIMAL(19,0); kiểm tra overflow tổng trước ghi. Không chuyển BigDecimal sang double hoặc Number của JS.
- occurredOn là ngày lịch ISO; trong MVP 1900-01-01 ≤ occurredOn ≤ ngày hiện tại tại Asia/Ho_Chi_Minh.
- createdAt/updatedAt là timestamp UTC. Inject Clock để test, không rải LocalDate.now() trong service.
- User chỉ thao tác resource của mình. Truy cập ID của người khác trả 404 giống ID không tồn tại.
- Không có userId từ request body. Không cho client ghi balance, allocated, available, createdAt.

## 2. Nhiều ví

Tên ví 1–80 ký tự sau trim; unique theo owner, không phân biệt hoa thường. Ví dụ BIDV, MB Bank, Tiền mặt. Ví mới có currency VND và openingBalance nhập một lần.

Ví có kind REGULAR hoặc SAVINGS, bắt buộc khi tạo và không đổi kind trong MVP. Một user có thể có nhiều ví mỗi loại. Goal chỉ gắn ví SAVINGS active; nhiều goal có thể cùng một ví. Thu/chi vẫn được phép trên ví SAVINGS nếu không vi phạm khả dụng. Tiền chưa phân bổ trong SAVINGS vẫn khả dụng; không tự coi toàn bộ số dư ví là tiền của mọi goal.

Đã xác nhận khi freeze v1 ngày 18/11/2026: không sửa openingBalance sau tạo ví. Chưa có chức năng điều chỉnh số dư riêng. Sửa tên ví được, có version để chống ghi đè. Đóng ví chỉ khi balance = 0 và allocated = 0; giữ lịch sử, không hard-delete. Ví đóng không nhận giao dịch mới và không được chọn cho transfer/allocation. Không sửa/xóa lịch sử liên quan ví đã đóng trong MVP.

Không tự tạo ví khi đăng ký. GET /me có walletSetupRequired=true nếu chưa có ví. Cần ít nhất một ví trước khi ghi thu/chi. Không tự chọn ví đầu tiên khi có nhiều ví; người dùng phải chọn walletId.

## 3. Số dư và tiền khả dụng

Theo phương án D06:
- balance(w) = openingBalance(w) + income(w) − expense(w) + transferIn(w) − transferOut(w).
- allocated(w) = tổng ALLOCATE(w) − tổng RELEASE(w).
- available(w) = balance(w) − allocated(w).
- totalBalance = tổng balance của tất cả ví cùng owner.
- totalAllocated = tổng allocated; totalAvailable = totalBalance − totalAllocated.

Các ví đóng có số dư 0 nên không thay đổi tổng. Toàn bộ số liệu dùng một snapshot nhất quán khi trả overview.

Bất biến: balance(w) ≥ allocated(w) ≥ 0; available(w) ≥ 0. Kiểm tra trạng thái cuối của toàn bộ lệnh, không phải chỉ số tiền riêng lẻ. Ví khác còn tiền không cho phép ví đang chọn bị âm.

Số dư là hiện tại trên toàn bộ dữ liệu; không kiểm tra âm tại mọi ngày lịch sử khi backdate trong MVP. Hệ quả này phải được nói rõ cho người dùng. Báo cáo tháng chỉ tổng hợp theo occurredOn, không phải số dư cuối tháng.

## 4. Thu/chi

Bắt buộc walletId, type, amount, categoryCode, occurredOn. note tùy chọn, tối đa 255 ký tự; nguồn MANUAL hoặc VOICE là nhãn UX, không chứng minh người dùng thật sự dùng AI.

Cho sửa đầy đủ các trường, kể cả walletId. Nếu đổi ví, khóa cả ví cũ và mới theo thứ tự ID; kiểm tra version và bất biến sau thay đổi.

Xóa khoản thu có thể làm thiếu tiền đã chi/phân bổ: từ chối 409 INSUFFICIENT_AVAILABLE_BALANCE, không tự xóa các khoản khác. Xóa khoản chi trả lại khả dụng. Thu/chi xóa mềm; không tính bản ghi deletedAt != null vào số dư/báo cáo.

Không cho sửa type mà giữ categoryCode không phù hợp. Category code không tồn tại/khác type → 422 CATEGORY_TYPE_MISMATCH hoặc INVALID_CATEGORY.

## 5. Tiết kiệm — D06 đã xác nhận

### Cách hiểu và hiển thị đã làm rõ ngày 16/11/2026

“TK tiết kiệm” là nhãn của ví, biểu diễn bằng kind=SAVINGS. Số dư thuộc ví; mục tiêu chỉ ghi nhận phần tiền trong ví mà người dùng dành cho mục đích cụ thể. Không cộng số tiền của mục tiêu thêm lần nữa vào tổng tài sản.

Ví dụ ví có 1.000.000 đồng:

| Mục tiêu | Đang phân bổ (currentAmount) | Số tiền đích (targetAmount) | Tiến độ |
|---|---:|---:|---:|
| Khoản khẩn cấp | 200.000 | 500.000 | 40% |
| Mua laptop | 400.000 | 20.000.000 | 2% |

Hiển thị: “Khoản khẩn cấp 200.000 / 500.000 đ”, “Mua laptop 400.000 / 20.000.000 đ”. Số trước dấu / là tiền đang dành cho riêng mục tiêu đó, không phải toàn bộ số dư ví hoặc phần tiền còn trống. Số sau là đích đến; đạt số này tương ứng hoàn thành 100%.

Tổng đã phân bổ = 600.000; chưa phân bổ/khả dụng = 400.000; số dư ví vẫn 1.000.000. Tổng target của các mục tiêu có thể lớn hơn số dư ví vì đây là các đích tương lai. Chỉ tổng tiền đang phân bổ mới bị giới hạn bởi số dư.

Người dùng tự tăng/giảm phân bổ. Ví dụ tăng Laptop từ 400.000 lên 700.000 thì thêm 300.000: đã phân bổ 900.000, chưa phân bổ 100.000, tiến độ Laptop 3,5%. Giảm Khoản khẩn cấp từ 200.000 xuống 100.000 trả 100.000 về phần chưa phân bổ. Các thao tác này không thay đổi số dư ví hoặc tổng thu/chi.

Tiền mới vào ví ở trạng thái chưa phân bổ; không tự chia vào mục tiêu. Đổi target chỉ đổi đích và tiến độ, không làm tăng currentAmount. Backend tiếp tục ghi lịch sử tăng/giảm bằng ALLOCATE/RELEASE; mobile có thể diễn đạt là “Thêm phân bổ” và “Giảm phân bổ”. RELEASE trong ngữ cảnh này là bỏ dành riêng cho mục tiêu, không phải rút tiền khỏi ví.

### Quy tắc lưu trữ và kiểm tra

Một goal thuộc user, có name (1–100), targetAmount > 0, deadline ≥ hôm nay khi tạo, không quá 2100-12-31. Đổi deadline mới không đặt vào quá khứ; goal cũ quá hạn vẫn tồn tại.

Mỗi goal bắt buộc có walletId thuộc một ví SAVINGS cùng owner. walletId bất biến sau tạo; không hỗ trợ chuyển goal sang ví khác trong MVP. Mỗi entry có goalId, type ALLOCATE/RELEASE, amount > 0; backend suy ra ví từ goal, không nhận walletId từ body entry. RELEASE trả khả dụng về chính ví gắn goal. Giới hạn release bằng net allocation của goal; không được rút phần thuộc goal khác cùng ví.

Goal currentAmount = tổng net allocations. Cho vượt target; progressPercent thực có thể >100, UI thanh progress giới hạn 100 nhưng số tiền vẫn đúng. Status suy ra: COMPLETED nếu currentAmount ≥ targetAmount; nếu chưa đủ và deadline < hôm nay thì OVERDUE; còn lại ACTIVE.

Entry là append-only, không sửa/xóa; dùng entry ngược để điều chỉnh. Ngày entry do server ghi, không backdate. Goal có net = 0 được archive; giữ lịch sử. Theo yêu cầu người dùng28/11/2026, goal archive được restore khi ví SAVINGS còn hoạt động và version khớp; giữ ID/wallet/deadline/lịch sử, không tự phân bổ tiền. Goal đang active với version hiện tại là no-op; ví đóng từ chối khôi phục. Rút tiền sau hoàn thành có thể đổi status về ACTIVE/OVERDUE.

Không ghi phân bổ/rút thành thu/chi. Không tự chi tiền khi goal hoàn thành.

Ví dụ: TRANSFER MB → Tiết kiệm 1.000.000; ALLOCATE 600.000 cho Laptop và 400.000 cho Dự phòng. Ví Tiết kiệm balance=1.000.000, allocated=1.000.000, available=0. Tổng tài sản không đổi qua cả ba thao tác. Muốn chi tiền Laptop phải RELEASE phần cần dùng rồi ghi EXPENSE; hoặc chuyển phần đã release sang ví khác rồi chi.

## 6. Chuyển ví — D07 đã xác nhận

Chỉ là ghi sổ, không chuyển tiền ngân hàng thật. Hai ví khác nhau, cùng owner, đều active, cùng VND. amount > 0; không phí trong MVP.

- Nguồn giảm balance và available cùng amount.
- Đích tăng balance và available cùng amount.
- Tổng tài sản người dùng không đổi; tổng thu/chi không đổi.
- Không chuyển phần đang phân bổ vào goal. Muốn chuyển: RELEASE về ví nguồn → transfer → ALLOCATE lại từ ví đích.
- Transfer lưu riêng, không tạo thêm income/expense làm sai thống kê.
- Đã xác nhận khi freeze v1 ngày 18/11/2026: append-only, không sửa/xóa transfer; list sort occurredOn DESC,id DESC. Điều chỉnh bằng transfer ngược có ghi chú, vẫn phải đủ khả dụng.
- UNKNOWN không phải transfer/transaction hợp lệ. Các lệnh ghi tiền chỉ nhận INCOME, EXPENSE hoặc request TRANSFER đã xác định đủ ví nguồn/đích.

## 7. Retry và chỉnh sửa đồng thời

Mọi lệnh tạo dữ liệu tiền cần Idempotency-Key UUID v4 trong header. Scope unique (userId,key), hash gồm method + path chuẩn hóa + payload chuẩn hóa; payload chuẩn hóa theo DTO, không theo thứ tự key JSON.

Cùng key/nội dung trả response đã lưu mà không ghi lại; cùng key khác nội dung → 409 IDEMPOTENCY_KEY_REUSED. Không lưu lỗi nghiệp vụ vào idempotency. Giữ bản ghi thành công suốt MVP; chưa có TTL. Không áp dụng cơ chế này cho login/refresh.

PATCH/DELETE yêu cầu version từ lần đọc cuối. PATCH body có version; DELETE query có version. Sai version → 409 STALE_RESOURCE; mobile tải lại và cho người dùng xem thay đổi. Không tự ghi đè.

## 8. Ví dụ nghiệm thu nhiều ví

BIDV 300.000; MB 500.000; Tiền mặt 200.000 → totalBalance 1.000.000.
Giả sử BIDV là ví SAVINGS, goal Laptop gắn BIDV. Phân bổ 100.000 → totalAllocated 100.000; BIDV available 200.000; totalAvailable 900.000.
Chi BIDV 250.000 → từ chối dù toàn bộ ví còn tiền.
Chuyển MB → BIDV 100.000 → MB balance 400.000; BIDV balance 400.000, available 300.000; totalBalance vẫn 1.000.000.
Sau đó chi BIDV 250.000 → BIDV balance 150.000, available 50.000; totalBalance 750.000; totalAvailable 650.000.

## Voice T10 — subset đã chốt28/11/2026

D25/D26: chỉ adapter/stub503 và mock provider trong test; WAV PCM16mono16kHz/30giây/10MiB. AI không ghi tài chính, READY chỉ là form đủ dữ liệu và vẫn cần user xác nhận qua API tài chính với owner/funds/idempotency kiểm lại. Không tự chọn ví đầu tiên; hint chỉ bổ sung thu/chi, transfer cần hai ví. Default không có provider thì503, không giảtranscript/READY. Xem T10_VOICE.md.
