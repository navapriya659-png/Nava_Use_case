import pytest
import os
import time
import datetime
import logging
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Configure logging
LOG_FILE = os.path.join(os.getcwd(), "artifacts", "test_execution.log")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, mode='w'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# List to store results for Excel
test_results = []

@pytest.fixture
def driver(request):
    """Initialize Chrome WebDriver and capture artifacts on teardown"""
    logger.info(f"Starting test: {request.node.name}")
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless") # Uncomment for headless execution
    
    try:
        driver_path = ChromeDriverManager().install()
        # Ensure we point to the actual chromedriver executable
        if os.name == 'nt':
            exe_path = os.path.join(os.path.dirname(driver_path), "chromedriver.exe")
        else:
            exe_path = driver_path
            
        service = Service(exe_path)
        driver = webdriver.Chrome(service=service, options=options)
        driver.maximize_window()
    except Exception as e:
        logger.error(f"Failed to initialize WebDriver: {e}")
        raise e

    yield driver

    # create artifacts directory if missing
    outdir = os.path.join(os.getcwd(), "artifacts")
    os.makedirs(outdir, exist_ok=True)

    # timestamp for unique filenames
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    png_name = os.path.join(outdir, f"screenshot_{request.node.name}_{ts}.png")
    html_name = os.path.join(outdir, f"page_{request.node.name}_{ts}.html")

    status = "Passed"
    error_msg = ""
    
    # Check if test failed
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        status = "Failed"
        error_msg = str(request.node.rep_call.longrepr.reprcrash.message)

    try:
        driver.save_screenshot(png_name)
        with open(html_name, "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        logger.info(f"Artifacts saved for {request.node.name}: {png_name}")
    except Exception as e:
        logger.error(f"Failed to capture artifacts for {request.node.name}: {e}")

    # Record result for Excel
    test_results.append({
        "Test Case Name": request.node.name,
        "Execution Status": status,
        "Screenshot": os.path.basename(png_name),
        "Error Details": error_msg,
        "Timestamp": ts
    })

    driver.quit()
    logger.info(f"Finished test: {request.node.name}")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # execute all other hooks to obtain the report object
    outcome = yield
    rep = outcome.get_result()
    # set a report attribute for each phase of a call, which can
    # be "setup", "call", "teardown"
    setattr(item, "rep_" + rep.when, rep)

def save_excel_report():
    df = pd.DataFrame(test_results)
    excel_path = os.path.join(os.getcwd(), "artifacts", "test_results.xlsx")
    df.to_excel(excel_path, index=False)
    logger.info(f"Excel report saved: {excel_path}")

class TestDemoWebShop:
    """Test cases for DemoWebShop - demowebshop.tricentis.com"""

    BASE_URL = "https://demowebshop.tricentis.com"

    def test_01_featured_products_add_to_cart(self, driver):
        """Test Case 1: Access FEATURED PRODUCTS section and click Add to cart button for Simple Computer"""
        logger.info("Accessing BASE_URL")
        driver.get(self.BASE_URL)
        
        logger.info("Waiting for product items")
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "product-item"))
        )
        
        logger.info("Looking for Simple Computer")
        simple_computer = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Simple Computer')]"))
        )
        simple_computer.click()
        
        time.sleep(2)
        
        logger.info("Clicking Add to Cart")
        add_to_cart_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "add-to-cart-button-1"))
        )
        add_to_cart_btn.click()
        
        success_message = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "success"))
        )
        assert "added to the cart" in success_message.text.lower()
        logger.info("✓ Test 1 Passed: Simple Computer added to cart successfully")

    def test_02_newsletter_subscription(self, driver):
        """Test Case 2: Sign up for our newsletter and click on Subscribe button"""
        driver.get(self.BASE_URL)
        time.sleep(2)
        
        logger.info("Scrolling to newsletter section")
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        
        newsletter_email = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "newsletter-email"))
        )
        
        test_email = "testuser@example.com"
        newsletter_email.clear()
        newsletter_email.send_keys(test_email)
        
        logger.info(f"Subscribing with email: {test_email}")
        subscribe_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "newsletter-subscribe-button"))
        )
        subscribe_btn.click()
        
        time.sleep(2)
        
        success_notification = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "success"))
        )
        logger.info(f"✓ Test 2 Passed: Newsletter subscription successful")

    def test_03_feedback_good_rating(self, driver):
        """Test Case 3: Give feedback radio button as 'Good'"""
        driver.get(self.BASE_URL)
        time.sleep(2)
        
        logger.info("Scrolling to poll section")
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        
        good_radio_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//input[@type='radio'][@value='2']"))
        )
        logger.info("Selecting 'Good' radio button")
        good_radio_button.click()
        
        time.sleep(1)
        assert good_radio_button.is_selected(), "Good radio button should be selected"
        logger.info("✓ Test 3 Passed: 'Good' feedback radio button selected successfully")

    def test_04_view_all_link(self, driver):
        """Test Case 4: Click on View all link"""
        driver.get(self.BASE_URL)
        
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "product-item"))
        )
        
        time.sleep(2)
        
        logger.info("Looking for 'View all' link")
        # Note: 'View all' might not be present on the homepage depending on state, 
        # but following user's original logic.
        view_all_link = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'View all')]"))
        )
        view_all_link.click()
        
        time.sleep(2)
        
        products = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "product-item"))
        )
        assert len(products) > 0, "Products should be displayed"
        logger.info(f"✓ Test 4 Passed: View all link clicked")

    def test_05_login_with_invalid_credentials_fails(self, driver):
        """Test Case 5: Click on Log in button with invalid credentials - should fail"""
        driver.get(self.BASE_URL)
        time.sleep(2)
        
        logger.info("Navigating to login page")
        login_link = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Log in')]"))
        )
        login_link.click()
        
        time.sleep(2)
        
        email_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "Email"))
        )
        password_input = driver.find_element(By.ID, "Password")
        
        invalid_email = "invaliduser@example.com"
        invalid_password = "invalidpassword123"
        
        logger.info(f"Attempting login with: {invalid_email}")
        email_input.clear()
        email_input.send_keys(invalid_email)
        password_input.clear()
        password_input.send_keys(invalid_password)
        
        login_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//input[@value='Log in']"))
        )
        login_btn.click()
        
        time.sleep(2)
        
        error_message = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".message-error, .validation-summary-errors"))
        )
        assert error_message is not None
        text = error_message.text.lower()
        assert "login was unsuccessful" in text or "credentials provided are incorrect" in text or "invalid" in text
        logger.info("✓ Test 5 Passed: Login with invalid credentials failed as expected")

@pytest.fixture(scope="session", autouse=True)
def session_finish_handler(request):
    yield
    save_excel_report()

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
