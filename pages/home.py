import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class HomePage:
    URL = "file:///C:/NHA/kiem_thu_phan_mem/demo-store/index.html"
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
        time.sleep(self.ACTION_DELAY if seconds is None else seconds)

    def open(self):
        self.driver.get(self.URL)
        self.wait.until(EC.element_to_be_clickable(self.ACCOUNT))
        self.pause()
        return self

    def openLogin(self):
        if not self.driver.current_url.startswith("file://"):
            self.open()
        self.driver.find_element(*self.ACCOUNT).click()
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