import re
import pytest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.checkout_page import CheckoutPage


VALID_CHECKOUT_DATA = {
    "full-name": "Nguyen Duc Ha Nha",
    "address": "33 Nam Cao, Hòa Khánh",
    "city": "Đà Nẵng",
    "zip": "650000",
    "country": "Vietnam",
    "card-number": "4111-1111-1111-1111",
    "card-name": "NGUYEN DUC HA NHA",
    "expiry": "12/29",
    "cvv": "840",
}


def make_data(**overrides):
    data = VALID_CHECKOUT_DATA.copy()
    data.update(overrides)
    return data


# ---------- Nhóm 1: Thanh toán hợp lệ ----------
@pytest.mark.parametrize("overrides", [
    {},
    {"card-number": "4111 1111 1111 1111", "cvv": "1234"},
    {"full-name": "Nguyễn Văn Á-B.", "card-name": "O'Connor Jr."},
    {"card-number": "1234567890123"},       # biên dưới: 13 chữ số
    {"card-number": "1234567890123456789"}, # biên trên: 19 chữ số
])
def test_tc01_checkout_thanh_cong(driver, overrides):
    page = CheckoutPage(driver).open_after_login()
    page.fill_form(make_data(**overrides))
    page.place_order()

    success_el = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(page.SUCCESS_MESSAGE)
    )
    page.pause(1)
    print(success_el)
    assert "Your order has been placed successfully!" in success_el.text
    assert re.search(r"Your order number is: #\d{6}", driver.page_source)
    assert driver.find_element(*page.CART_COUNT).text == "0"


def test_tc02_checkout_huy_don_hang(driver):
    page = CheckoutPage(driver).open_after_login()
    page.pause(3)
    page.cancel_order()

    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(page.CHECKOUT_BTN)
    )
    page.pause(1)
    assert "Order cancelled." in page.get_notification()


# ---------- Nhóm 2: Kiểm tra các trường bắt buộc ----------
def test_tc03_checkout_bo_trong_tat_ca_truong(driver):
    page = CheckoutPage(driver).open_after_login()
    page.place_order()

    expected_required = {
        "full-name": "Full Name is required.",
        "address": "Address is required.",
        "city": "City is required.",
        "zip": "ZIP Code is required.",
        "country": "Country is required.",
        "card-number": "Card Number is required.",
        "card-name": "Name on Card is required.",
        "expiry": "Expiry Date is required.",
        "cvv": "CVV is required.",
    }
    for field_id, msg in expected_required.items():
        assert page.get_field_error(field_id) == msg
        assert page.has_input_error(field_id)

    assert "Please fix the validation errors" in page.get_notification()
    active_id = driver.execute_script("return document.activeElement.id;")
    assert active_id == "full-name"


# ---------- Nhóm 3: Kiểm tra quy tắc validate từng trường ----------
@pytest.mark.parametrize("field_id, bad_value, expected_error", [
    # Full Name & Name on Card
    ("full-name", "A", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("full-name", "Nguyen 123", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("full-name", "Nguyen@A", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("full-name", "---", "Full Name must contain only valid letters (no numbers or special characters)."),
    ("card-name", "B", "Name on Card must contain only valid letters (no numbers or special characters)."),
    ("card-name", "User99", "Name on Card must contain only valid letters (no numbers or special characters)."),

    # Address / City / Country (chỉ khoảng trắng)
    ("address", "   ", "Address is required."),
    ("city", "   ", "City is required."),
    ("country", "   ", "Country is required."),

    # ZIP Code
    ("zip", "70000A", "ZIP Code must contain digits only."),
    ("zip", "700-00", "ZIP Code must contain digits only."),

    # Card Number
    ("card-number", "4111-1111-ABCD-1111", "Card Number must contain only digits (spaces or hyphens allowed)."),
    ("card-number", "123456789012", "Card Number must be between 13 and 19 digits."),
    ("card-number", "12345678901234567890", "Card Number must be between 13 and 19 digits."),

    # Expiry Date
    ("expiry", "1229", "Expiry Date must be in MM/YY format."),
    ("expiry", "1/29", "Expiry Date must be in MM/YY format."),
    ("expiry", "00/29", "Expiry month must be between 01 and 12."),
    ("expiry", "13/29", "Expiry month must be between 01 and 12."),
    ("expiry", "01/20", "Card has expired. Please use a valid expiry date."),

    # CVV
    ("cvv", "12", "CVV must be 3 or 4 digits."),
    ("cvv", "12345", "CVV must be 3 or 4 digits."),
    ("cvv", "12a", "CVV must be 3 or 4 digits."),
])
def test_tc04_checkout_validate_tung_truong(driver, field_id, bad_value, expected_error):
    page = CheckoutPage(driver).open_after_login()
    page.fill_form(make_data(**{field_id: bad_value}))
    page.place_order()

    assert page.get_field_error(field_id) == expected_error
    assert page.has_input_error(field_id)
    assert driver.execute_script("return document.activeElement.id;") == field_id


# ---------- Nhóm 4: Xóa lỗi realtime khi nhập lại đúng ----------
def test_tc05_checkout_xoa_loi_khi_nhap_lai_hop_le(driver):
    page = CheckoutPage(driver).open_after_login()
    page.fill_form(make_data(zip="ABC", cvv="12"))
    page.place_order()

    assert page.get_field_error("zip") == "ZIP Code must contain digits only."
    assert page.get_field_error("cvv") == "CVV must be 3 or 4 digits."

    page.fill_field("zip", "700000")
    page.pause()
    assert page.get_field_error("zip") == ""
    assert not page.has_input_error("zip")

    page.fill_field("cvv", "123")
    page.pause()
    assert page.get_field_error("cvv") == ""
    assert not page.has_input_error("cvv")
