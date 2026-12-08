# Kiểm thử chức năng Thanh toán (Checkout)

Bộ kiểm thử tự động bằng Selenium + Pytest cho trang `demo-store/index.html`, xây dựng theo mô hình Page Object Model (`pages/home.py`, `pages/checkout_page.py`).

## Cấu trúc dự án

- `pages/home.py`: Điều hướng trang chủ và đăng nhập (`admin` / `admin`).
- `pages/checkout_page.py`: Thêm sản phẩm vào giỏ, mở trang thanh toán, điền form, đặt hàng / hủy đơn và đọc thông báo lỗi.
- `test_checkout.py`: Chứa 5 hàm kiểm thử (`TC01` – `TC05`), mở rộng thành **30 test case** qua `@pytest.mark.parametrize`.
- `conftest.py`: Cấu hình fixture `driver` (Chrome) và tự động chụp ảnh màn hình khi test fail.
- `requirements.txt`: Danh sách thư viện cần thiết.

> **Chế độ quan sát bằng mắt (`ACTION_DELAY = 0.7` giây):**  
> Các thao tác chuyển trang và bấm nút có độ trễ `0.7s` (có thể chỉnh ở `HomePage.ACTION_DELAY` và `CheckoutPage.ACTION_DELAY`) để mắt người kịp theo dõi. Thao tác nhập chữ (`send_keys`) giữ nguyên tốc độ bình thường.

---

## Danh sách chi tiết 30 Test Case

| STT | Hàm kiểm thử | Nhóm | Trường / Dữ liệu đầu vào | Kết quả mong đợi |
| :-: | --- | --- | --- | --- |
| 1 | `test_tc01_checkout_thanh_cong[overrides0]` | Thanh toán hợp lệ | Dữ liệu chuẩn (`VALID_CHECKOUT_DATA`: thẻ `4111-1111-1111-1111`, CVV `840`, hết hạn `12/29`) | Hiển thị `"Your order has been placed successfully!"`, có mã đơn `#xxxxxx`, `#cart-count` về `0`. |
| 2 | `test_tc01_checkout_thanh_cong[overrides1]` | Thanh toán hợp lệ | `card-number`: `"4111 1111 1111 1111"` (khoảng trắng), `cvv`: `"1234"` (4 số) | Đặt hàng thành công, có mã đơn `#xxxxxx`, `#cart-count` về `0`. |
| 3 | `test_tc01_checkout_thanh_cong[overrides2]` | Thanh toán hợp lệ | `full-name`: `"Nguyễn Văn Á-B."`, `card-name`: `"O'Connor Jr."` (Unicode, `.`, `'`, `-`) | Đặt hàng thành công, có mã đơn `#xxxxxx`, `#cart-count` về `0`. |
| 4 | `test_tc01_checkout_thanh_cong[overrides3]` | Thanh toán hợp lệ | `card-number`: `"1234567890123"` (biên dưới: 13 chữ số) | Đặt hàng thành công, có mã đơn `#xxxxxx`, `#cart-count` về `0`. |
| 5 | `test_tc01_checkout_thanh_cong[overrides4]` | Thanh toán hợp lệ | `card-number`: `"1234567890123456789"` (biên trên: 19 chữ số) | Đặt hàng thành công, có mã đơn `#xxxxxx`, `#cart-count` về `0`. |
| 6 | `test_tc02_checkout_huy_don_hang` | Hủy đơn hàng | Nhấn nút **Cancel Order** (`#cancel-order-btn`) | Quay về trang giỏ hàng (`#checkout-btn` hiển thị), thông báo `"Order cancelled."`. |
| 7 | `test_tc03_checkout_bo_trong_tat_ca_truong` | Trường bắt buộc | Bỏ trống tất cả 9 trường và nhấn **Place Order** | Cả 9 trường hiện `"<Label> is required."`, có `input-error` & `aria-invalid="true"`, thông báo lỗi chung và focus vào `#full-name`. |
| 8 | `test_tc04_checkout_validate_tung_truong` | Validate tên | `full-name = "A"` (1 ký tự) | Báo lỗi `"Full Name must contain only valid letters (no numbers or special characters)."`, focus `#full-name`. |
| 9 | `test_tc04_checkout_validate_tung_truong` | Validate tên | `full-name = "Nguyen 123"` (chứa số) | Báo lỗi `"Full Name must contain only valid letters (no numbers or special characters)."`, focus `#full-name`. |
| 10 | `test_tc04_checkout_validate_tung_truong` | Validate tên | `full-name = "Nguyen@A"` (ký tự đặc biệt) | Báo lỗi `"Full Name must contain only valid letters (no numbers or special characters)."`, focus `#full-name`. |
| 11 | `test_tc04_checkout_validate_tung_truong` | Validate tên | `full-name = "---"` (không có chữ cái) | Báo lỗi `"Full Name must contain only valid letters (no numbers or special characters)."`, focus `#full-name`. |
| 12 | `test_tc04_checkout_validate_tung_truong` | Validate tên thẻ | `card-name = "B"` (1 ký tự) | Báo lỗi `"Name on Card must contain only valid letters (no numbers or special characters)."`, focus `#card-name`. |
| 13 | `test_tc04_checkout_validate_tung_truong` | Validate tên thẻ | `card-name = "User99"` (chứa số) | Báo lỗi `"Name on Card must contain only valid letters (no numbers or special characters)."`, focus `#card-name`. |
| 14 | `test_tc04_checkout_validate_tung_truong` | Validate địa chỉ | `address = "   "` (chỉ khoảng trắng) | Báo lỗi `"Address is required."`, focus `#address`. |
| 15 | `test_tc04_checkout_validate_tung_truong` | Validate thành phố | `city = "   "` (chỉ khoảng trắng) | Báo lỗi `"City is required."`, focus `#city`. |
| 16 | `test_tc04_checkout_validate_tung_truong` | Validate quốc gia | `country = "   "` (chỉ khoảng trắng) | Báo lỗi `"Country is required."`, focus `#country`. |
| 17 | `test_tc04_checkout_validate_tung_truong` | Validate ZIP | `zip = "70000A"` (chứa chữ cái) | Báo lỗi `"ZIP Code must contain digits only."`, focus `#zip`. |
| 18 | `test_tc04_checkout_validate_tung_truong` | Validate ZIP | `zip = "700-00"` (chứa dấu gạch ngang) | Báo lỗi `"ZIP Code must contain digits only."`, focus `#zip`. |
| 19 | `test_tc04_checkout_validate_tung_truong` | Validate số thẻ | `card-number = "4111-1111-ABCD-1111"` (chứa chữ cái) | Báo lỗi `"Card Number must contain only digits (spaces or hyphens allowed)."`, focus `#card-number`. |
| 20 | `test_tc04_checkout_validate_tung_truong` | Validate số thẻ | `card-number = "123456789012"` (12 chữ số, dưới biên) | Báo lỗi `"Card Number must be between 13 and 19 digits."`, focus `#card-number`. |
| 21 | `test_tc04_checkout_validate_tung_truong` | Validate số thẻ | `card-number = "12345678901234567890"` (20 chữ số, vượt biên) | Báo lỗi `"Card Number must be between 13 and 19 digits."`, focus `#card-number`. |
| 22 | `test_tc04_checkout_validate_tung_truong` | Validate ngày hết hạn | `expiry = "1229"` (thiếu dấu `/`) | Báo lỗi `"Expiry Date must be in MM/YY format."`, focus `#expiry`. |
| 23 | `test_tc04_checkout_validate_tung_truong` | Validate ngày hết hạn | `expiry = "1/29"` (tháng chỉ có 1 chữ số) | Báo lỗi `"Expiry Date must be in MM/YY format."`, focus `#expiry`. |
| 24 | `test_tc04_checkout_validate_tung_truong` | Validate ngày hết hạn | `expiry = "00/29"` (tháng = `00`) | Báo lỗi `"Expiry month must be between 01 and 12."`, focus `#expiry`. |
| 25 | `test_tc04_checkout_validate_tung_truong` | Validate ngày hết hạn | `expiry = "13/29"` (tháng = `13`) | Báo lỗi `"Expiry month must be between 01 and 12."`, focus `#expiry`. |
| 26 | `test_tc04_checkout_validate_tung_truong` | Validate ngày hết hạn | `expiry = "01/20"` (thẻ đã hết hạn) | Báo lỗi `"Card has expired. Please use a valid expiry date."`, focus `#expiry`. |
| 27 | `test_tc04_checkout_validate_tung_truong` | Validate CVV | `cvv = "12"` (2 chữ số) | Báo lỗi `"CVV must be 3 or 4 digits."`, focus `#cvv`. |
| 28 | `test_tc04_checkout_validate_tung_truong` | Validate CVV | `cvv = "12345"` (5 chữ số) | Báo lỗi `"CVV must be 3 or 4 digits."`, focus `#cvv`. |
| 29 | `test_tc04_checkout_validate_tung_truong` | Validate CVV | `cvv = "12a"` (chứa chữ cái) | Báo lỗi `"CVV must be 3 or 4 digits."`, focus `#cvv`. |
| 30 | `test_tc05_checkout_xoa_loi_khi_nhap_lai_hop_le` | Xóa lỗi realtime | Submit với `zip="ABC"`, `cvv="12"`, sau đó nhập lại `zip="700000"`, `cvv="123"` | Thông báo lỗi và class `input-error` ở `zip`, `cvv` biến mất ngay khi nhập lại đúng. |

---

## Cài đặt & chạy kiểm thử

Cài đặt thư viện (nếu tạo môi trường mới):

```powershell
pip install -r requirements.txt
```

Chạy toàn bộ 30 test case:

```powershell
pytest
```

Chạy riêng một nhóm theo mã (ví dụ `tc01`, `tc02`, `tc04`):

```powershell
pytest test_checkout.py -k tc01
```
