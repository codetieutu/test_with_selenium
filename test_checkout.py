import re
import pytest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from checkout_data import (
    get_cart_qty_guard_cases,
    get_invalid_field_cases,
    get_required_field_errors,
    get_valid_checkout_cases,
    make_data,
)
from pages.checkout_page import CheckoutPage


# ---------- Nhóm 1: Thanh toán hợp lệ (Data-Driven từ CSV) ----------
@pytest.mark.parametrize("form_data, description", get_valid_checkout_cases())
def test_tc01_checkout_thanh_cong(driver, form_data, description):
    page = CheckoutPage(driver).open_after_login()
    page.fill_form(form_data)
    page.place_order()

    success_el = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(page.SUCCESS_MESSAGE)
    )
    page.pause(1)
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


# ---------- Nhóm 2: Kiểm tra các trường bắt buộc (Data-Driven từ CSV) ----------
def test_tc03_checkout_bo_trong_tat_ca_truong(driver):
    page = CheckoutPage(driver).open_after_login()
    page.place_order()

    for field_id, msg in get_required_field_errors().items():
        assert page.get_field_error(field_id) == msg
        assert page.has_input_error(field_id)

    assert "Please fix the validation errors" in page.get_notification()
    active_id = driver.execute_script("return document.activeElement.id;")
    assert active_id == "full-name"


# ---------- Nhóm 3: Kiểm tra quy tắc validate từng trường (Data-Driven từ CSV) ----------
@pytest.mark.parametrize(
    "form_data, field_id, expected_error", get_invalid_field_cases()
)
def test_tc04_checkout_validate_tung_truong(driver, form_data, field_id, expected_error):
    page = CheckoutPage(driver).open_after_login()
    page.fill_form(form_data)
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


# ---------- Nhóm 5: Kiểm tra biên giỏ hàng & số lượng tồn kho (Data-Driven từ CSV) ----------
@pytest.mark.parametrize("bad_qty, expected_qty", get_cart_qty_guard_cases())
def test_tc06_gio_hang_chan_so_luong_khong_hop_le(driver, bad_qty, expected_qty):
    page = CheckoutPage(driver).open_cart_after_login()
    page.set_cart_quantity(bad_qty)

    assert page.get_cart_quantity_value() == expected_qty
    assert driver.find_element(*page.CART_COUNT).text == expected_qty


def test_tc07_gio_hang_trong_khong_the_checkout(driver):
    page = CheckoutPage(driver).open_cart_after_login()
    page.remove_first_cart_item()

    empty_el = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located(page.SUCCESS_MESSAGE)
    )
    assert "Your cart is empty" in empty_el.text
    assert not page.has_checkout_button()
    assert driver.find_element(*page.CART_COUNT).text == "0"


def test_tc08_san_pham_khong_tang_vuot_ton_kho(driver):
    page = CheckoutPage(driver).open_first_product_detail()
    qty_input = driver.find_element(*page.PRODUCT_QTY_INPUT)
    max_stock = qty_input.get_attribute("max")

    driver.execute_script("arguments[0].value = arguments[1];", qty_input, max_stock)
    driver.find_element(*page.INCREASE_QTY_BTN).click()
    page.pause()

    assert qty_input.get_attribute("value") == max_stock
