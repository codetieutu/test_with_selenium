import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import is_headless
from pages.home import HomePage


class CheckoutPage:
    ACTION_DELAY = 0.7

    ADD_TO_CART_BTN = (By.CSS_SELECTOR, ".add-to-cart-btn")
    VIEW_PRODUCT_BTN = (By.CSS_SELECTOR, ".view-product-btn")
    PRODUCT_QTY_INPUT = (By.ID, "product-qty")
    INCREASE_QTY_BTN = (By.ID, "increase-qty")
    CART_LINK = (By.ID, "cart-link")
    CART_COUNT = (By.ID, "cart-count")
    CART_QTY_INPUT = (By.CSS_SELECTOR, ".cart-qty")
    REMOVE_CART_ITEM_BTN = (By.CSS_SELECTOR, ".remove-cart-item")
    CHECKOUT_BTN = (By.ID, "checkout-btn")

    FULL_NAME = (By.ID, "full-name")
    ADDRESS = (By.ID, "address")
    CITY = (By.ID, "city")
    ZIP = (By.ID, "zip")
    COUNTRY = (By.ID, "country")
    CARD_NUMBER = (By.ID, "card-number")
    CARD_NAME = (By.ID, "card-name")
    EXPIRY = (By.ID, "expiry")
    CVV = (By.ID, "cvv")

    PLACE_ORDER_BTN = (By.ID, "place-order-btn")
    CANCEL_ORDER_BTN = (By.ID, "cancel-order-btn")
    NOTIFICATION = (By.ID, "notification")
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, ".empty-message")
    CONTINUE_SHOPPING_BTN = (By.ID, "continue-shopping-success")

    FIELD_LOCATORS = {
        "full-name": FULL_NAME,
        "address": ADDRESS,
        "city": CITY,
        "zip": ZIP,
        "country": COUNTRY,
        "card-number": CARD_NUMBER,
        "card-name": CARD_NAME,
        "expiry": EXPIRY,
        "cvv": CVV,
    }

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def pause(self, seconds=None):
        if is_headless():
            return
        time.sleep(self.ACTION_DELAY if seconds is None else seconds)

    def login_and_add_first_item(self, username="admin", password="admin"):
        home = HomePage(self.driver).openLogin()
        home.login(username, password)
        self.wait.until(lambda d: home.is_logged_in())
        self.wait.until(EC.element_to_be_clickable(self.ADD_TO_CART_BTN)).click()
        self.pause()
        return self

    def click_element(self, locator):
        el = self.wait.until(EC.presence_of_element_located(locator))
        size = el.size
        if el.is_displayed() and size.get("width", 0) > 0 and size.get("height", 0) > 0:
            el.click()
        else:
            self.driver.execute_script("arguments[0].click();", el)

    def open_cart_after_login(self, username="admin", password="admin"):
        self.login_and_add_first_item(username, password)
        self.click_element(self.CART_LINK)
        self.wait.until(EC.visibility_of_element_located(self.CHECKOUT_BTN))
        self.pause()
        return self

    def open_after_login(self, username="admin", password="admin"):
        self.open_cart_after_login(username, password)
        self.wait.until(EC.element_to_be_clickable(self.CHECKOUT_BTN)).click()
        self.wait.until(EC.visibility_of_element_located(self.PLACE_ORDER_BTN))
        self.pause()
        return self

    def set_cart_quantity(self, value):
        qty_input = self.wait.until(EC.visibility_of_element_located(self.CART_QTY_INPUT))
        self.driver.execute_script(
            "arguments[0].value = arguments[1];"
            "arguments[0].dispatchEvent(new Event('change', { bubbles: true }));",
            qty_input,
            str(value),
        )
        self.pause()

    def get_cart_quantity_value(self):
        return self.driver.find_element(*self.CART_QTY_INPUT).get_attribute("value")

    def remove_first_cart_item(self):
        self.wait.until(EC.element_to_be_clickable(self.REMOVE_CART_ITEM_BTN)).click()
        self.pause()

    def has_checkout_button(self):
        return len(self.driver.find_elements(*self.CHECKOUT_BTN)) > 0

    def open_first_product_detail(self, username="admin", password="admin"):
        home = HomePage(self.driver).openLogin()
        home.login(username, password)
        self.wait.until(lambda d: home.is_logged_in())
        self.wait.until(EC.element_to_be_clickable(self.VIEW_PRODUCT_BTN)).click()
        self.wait.until(EC.visibility_of_element_located(self.PRODUCT_QTY_INPUT))
        self.pause()
        return self

    def fill_field(self, field_id, value):
        el = self.driver.find_element(*self.FIELD_LOCATORS[field_id])
        el.clear()
        if value:
            el.send_keys(value)

    def fill_form(self, data):
        for field_id, value in data.items():
            self.fill_field(field_id, value)

    def place_order(self):
        self.driver.execute_script("window.scrollTo(0, 0);")
        self.pause()
        self.driver.find_element(*self.PLACE_ORDER_BTN).click()
        self.pause()

    def cancel_order(self):
        self.driver.execute_script("window.scrollTo(0, 0);")
        self.pause()
        self.driver.find_element(*self.CANCEL_ORDER_BTN).click()
        self.pause()

    def get_field_error(self, field_id):
        return self.driver.find_element(By.ID, f"error-{field_id}").text

    def has_input_error(self, field_id):
        el = self.driver.find_element(*self.FIELD_LOCATORS[field_id])
        classes = el.get_attribute("class") or ""
        return "input-error" in classes and el.get_attribute("aria-invalid") == "true"

    def get_notification(self):
        return (
            self.driver.find_element(*self.NOTIFICATION)
            .get_attribute("textContent")
            .strip()
        )
