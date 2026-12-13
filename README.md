# Kiểm thử chức năng Thanh toán & Giỏ hàng (Selenium + Pytest)

[![Selenium Checkout Tests](https://github.com/codetieutu/test_with_selenium/actions/workflows/selenium-test.yml/badge.svg)](https://github.com/codetieutu/test_with_selenium/actions/workflows/selenium-test.yml)

Bộ kiểm thử tự động bằng **Selenium + Pytest** theo mô hình **Page Object Model** kết hợp **Data-Driven Testing (CSV)**, xuất **báo cáo HTML trực quan** (biểu đồ tròn Pass/Fail, thời gian chạy từng test case, đính kèm ảnh chụp màn hình khi lỗi) và tích hợp **GitHub Actions CI/CD** chạy Headless Chrome tự động.

## Cấu trúc dự án

- `checkout_test_data.csv`: Bộ dữ liệu test tách rời (Data-Driven Testing) cho các kịch bản thanh toán hợp lệ, trường bắt buộc, validate từng trường và kiểm tra biên giỏ hàng.
- `checkout_data.py`: Bộ đọc dữ liệu từ `checkout_test_data.csv` bằng `csv.DictReader` cung cấp cho `@pytest.mark.parametrize`.
- `pages/home.py`: Điều hướng trang chủ và đăng nhập (`admin` / `admin`).
- `pages/checkout_page.py`: Thêm sản phẩm, thao tác giỏ hàng, điền form thanh toán, đặt hàng / hủy đơn và đọc thông báo lỗi.
- `test_checkout.py`: Chứa 8 nhóm kiểm thử (`TC01` – `TC08`), mở rộng thành **34 test case** tự động qua dữ liệu CSV.
- `conftest.py` & `pytest.ini`: Cấu hình Chrome / Headless Chrome, tự động chụp ảnh màn hình khi fail và xuất báo cáo `reports/report.html` có biểu đồ tròn Pass/Fail.
- `.github/workflows/selenium-test.yml`: Pipeline GitHub Actions tự động chạy toàn bộ test trên Headless Chrome mỗi lần push lên `main` và lưu Artifact `selenium-html-report`.
- `Link_GitHub.txt`: Chứa link repository, link tab GitHub Actions và huy hiệu trạng thái CI.

> **Chế độ quan sát bằng mắt (`ACTION_DELAY = 0.7` giây):**  
> Khi chạy ở máy local có giao diện, mỗi thao tác chuyển trang và bấm nút có độ trễ `0.7s`. Khi chạy `--headless` hoặc trên CI (`HEADLESS=1` / `CI=true`), độ trễ tự động tắt để chạy nhanh.

---

## Cài đặt & chạy kiểm thử

Cài đặt thư viện:

```powershell
pip install -r requirements.txt
```

Chạy toàn bộ 34 test case (có giao diện Chrome và tự xuất `reports/report.html`):

```powershell
pytest
```

Chạy chế độ Headless Chrome (giống GitHub Actions CI):

```powershell
pytest --headless
```

Chạy riêng một nhóm theo mã (ví dụ `tc01`, `tc04`, `tc06`):

```powershell
pytest test_checkout.py -k tc01
```

Mở báo cáo HTML trực quan sau khi chạy:

```powershell
start reports/report.html
```
