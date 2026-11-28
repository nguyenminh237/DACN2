# Mockup màn hình ứng dụng tài chính cá nhân

> Cập nhật 15/11/2026: đây là mockup phiên bản một ví trước đây. Đặc tả hiện hành ở [kế hoạch backend](../backend/README.md) đã đổi sang nhiều ví, transfer, mục tiêu gắn một ví tiết kiệm và refresh token. Không dùng các quy tắc cũ bên dưới để triển khai backend; ảnh cần được cập nhật khi làm UI.

Được tạo bằng công cụ image_gen tích hợp. Prompt gốc của từng ảnh nằm trong `prompts.json`.

| Ảnh | Màn hình |
|---|---|
| 01_tai_khoan_tong_quan.png | Đăng nhập, đăng ký, thiết lập ví, tổng quan |
| 02_giao_dich_thong_ke.png | Lịch sử, thêm giao dịch, chi tiết giao dịch, thống kê |
| 03_muc_tieu_tiet_kiem.png | Danh sách mục tiêu, tạo mục tiêu, chi tiết, phân bổ tiền |
| 04_nhap_lieu_giong_noi.png | Ghi âm, đang xử lý, xác nhận bản nháp, bổ sung thông tin |

## Khi triển khai React Native

- Đây là mockup hình ảnh để tham khảo giao diện, không phải mã ứng dụng hoặc đặc tả thay thế hai bản kế hoạch PDF.
- Giữ một ví và VND cố định trong MVP; không triển khai dropdown chọn ví/tiền tệ dù một số hình có biểu tượng mũi tên.
- Biểu đồ thực tế phải dựng từ dữ liệu: 50% ăn uống, 30% mua sắm, 20% di chuyển trong ví dụ. Không lấy tỷ lệ hình vẽ AI làm dữ liệu.
- Chuẩn hóa bộ icon, status bar và navigation khi triển khai. Biểu tượng thông báo ở tổng quan chỉ là chi tiết minh họa; thông báo không thuộc phạm vi MVP.
- Lịch sử trên tổng quan là một phần dữ liệu minh họa, không phải danh sách đầy đủ để cộng ra tổng tháng. Ngày lương minh họa có thể khác giữa các board; dùng một dataset thống nhất khi lập trình.
- Tiền đã phân bổ không phải khoản chi. Xác nhận bản nháp mới tạo giao dịch. Thiếu số tiền phải yêu cầu người dùng bổ sung.
- Mẫu tổng quan: số dư ban đầu 2.000.000, thu 10.000.000, chi 3.000.000, số dư 9.000.000, phân bổ 3.000.000, khả dụng 6.000.000 đồng.
