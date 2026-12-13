import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import BASE_URL, is_headless


class HomePage:
    URL = BASE_URL
    ACTION_DELAY = 0.7

    ACCOUNT = (By.ID, "account-link")
    CART = (By.ID, "cart-link")
    USERNAME = (By.ID, "username")
    PASSWORD = (By.ID, "password")
    SUBMIT = (By.CSS_SELECTOR, 'button[type="submit"]')
    LOGIN_ERROR = (By.ID, "login-error")
    LOGOUT_BTN = (By.ID, "logout-btn")
    NOTIFICATION = (By.ID, "notification")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def pause(self, seconds=None):
        if is_headless():
            return
        time.sleep(self.ACTION_DELAY if seconds is None else seconds)

    def open(self):
        self.driver.get(self.URL)
        self.wait.until(EC.presence_of_element_located(self.ACCOUNT))
        self.pause()
        return self

    def click_element(self, locator):
        el = self.wait.until(EC.presence_of_element_located(locator))
        size = el.size
        if el.is_displayed() and size.get("width", 0) > 0 and size.get("height", 0) > 0:
            el.click()
        else:
            self.driver.execute_script("arguments[0].click();", el)

    def openLogin(self):
        if self.driver.current_url != self.URL:
            self.open()
        self.click_element(self.ACCOUNT)
        self.wait.until(EC.visibility_of_element_located(self.USERNAME))
        self.pause()
        return self

    def login(self, username, password):
        self.driver.find_element(*self.USERNAME).clear()
        self.driver.find_element(*self.USERNAME).send_keys(username)
        self.driver.find_element(*self.PASSWORD).clear()
        self.driver.find_element(*self.PASSWORD).send_keys(password)
        self.driver.find_element(*self.SUBMIT).click()
        self.pause()

    def get_error(self):
        return self.driver.find_element(*self.LOGIN_ERROR).text

    def open_account(self):
        self.driver.find_element(*self.ACCOUNT).click()
        self.wait.until(EC.visibility_of_element_located(self.LOGOUT_BTN))
        return self

    def logout(self):
        self.driver.find_element(*self.LOGOUT_BTN).click()
        self.wait.until(EC.visibility_of_element_located(self.USERNAME))
        return self

    def is_logged_in(self):
        return self.driver.execute_script(
            "return localStorage.getItem('currentUser') !== null;"
        )
