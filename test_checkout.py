import re
import pytest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from checkout_data import (
    INVALID_FIELD_CASES,
    REQUIRED_FIELD_ERRORS,
    VALID_CHECKOUT_CASES,
    make_data,
)
from pages.checkout_page import CheckoutPage


# ---------- Nhóm 1: Thanh toán hợp lệ ----------
@pytest.mark.parametrize("overrides", VALID_CHECKOUT_CASES)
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

    for field_id, msg in REQUIRED_FIELD_ERRORS.items():
        assert page.get_field_error(field_id) == msg
        assert page.has_input_error(field_id)

    assert "Please fix the validation errors" in page.get_notification()
    active_id = driver.execute_script("return document.activeElement.id;")
    assert active_id == "full-name"


# ---------- Nhóm 3: Kiểm tra quy tắc validate từng trường ----------
@pytest.mark.parametrize("field_id, bad_value, expected_error", INVALID_FIELD_CASES)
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
