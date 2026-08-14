import time
import logging
import os
import pandas as pd

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException

import config

# Setup Dedicated Logger
logger = logging.getLogger("OrangeHRM_RPA")
logger.setLevel(logging.INFO)

if not logger.handlers:
    file_handler = logging.FileHandler(config.LOG_FILE_PATH, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
    logger.addHandler(console_handler)


def setup_driver(headless=None):
    """
    Configures and initializes Chrome WebDriver.
    """
    if headless is None:
        headless = config.HEADLESS

    logger.info("Browser launched")
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        logger.info("Running in headless mode")
    else:
        logger.info("Running in visible mode")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(3)
    return driver


def login(driver, wait, username, password):
    """
    Opens OrangeHRM website and logs in with provided credentials.
    """
    logger.info(f"Opening website: {config.BASE_URL}")
    driver.get(config.BASE_URL)

    logger.info("Login started")
    user_input = wait.until(EC.visibility_of_element_located((By.NAME, "username")))
    pass_input = wait.until(EC.visibility_of_element_located((By.NAME, "password")))

    user_input.clear()
    user_input.send_keys(username)
    pass_input.clear()
    pass_input.send_keys(password)

    submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']")))
    submit_btn.click()

    # Check for login failure message or successful dashboard loading
    try:
        wait.until(
            lambda d: "dashboard" in d.current_url.lower() or 
                      len(d.find_elements(By.XPATH, "//div[contains(@class, 'oxd-alert--error')]")) > 0 or
                      len(d.find_elements(By.XPATH, "//h6[text()='Dashboard']")) > 0
        )
    except TimeoutException:
        logger.error("ERROR - Login failed due to timeout")
        raise Exception("Login timeout. OrangeHRM server did not respond in time.")

    # If error alert is present
    error_alerts = driver.find_elements(By.XPATH, "//div[contains(@class, 'oxd-alert--error')]")
    if error_alerts:
        error_msg = error_alerts[0].text.strip().replace("\n", " - ")
        logger.error(f"ERROR - Login failed: {error_msg}")
        raise ValueError(f"Login failed: {error_msg}")

    logger.info("Login successful")


def navigate_to_pim(driver, wait):
    """
    Navigates to the PIM module section.
    """
    logger.info("Navigating to PIM section")
    try:
        pim_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, 'viewPimModule')]")))
        pim_link.click()
    except Exception:
        logger.info("Sidebar click fallback: navigating directly to PIM URL")
        driver.get(f"{config.BASE_URL}/web/index.php/pim/viewEmployeeList")

    wait.until(EC.presence_of_element_located((By.XPATH, "//h6[text()='PIM']")))
    logger.info("PIM section opened successfully")


def add_employee(driver, wait, first_name, last_name, employee_id):
    """
    Navigates to Add Employee tab and fills details.
    """
    logger.info("Add Employee page opened")
    try:
        add_emp_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[text()='Add Employee']")))
        add_emp_tab.click()
    except Exception:
        logger.info("Tab click fallback: navigating directly to Add Employee URL")
        driver.get(f"{config.BASE_URL}/web/index.php/pim/addEmployee")

    first_name_input = wait.until(EC.visibility_of_element_located((By.NAME, "firstName")))
    last_name_input = driver.find_element(By.NAME, "lastName")
    emp_id_input = driver.find_element(By.XPATH, "//label[text()='Employee Id']/parent::div/following-sibling::div//input")

    first_name_input.clear()
    first_name_input.send_keys(first_name)

    last_name_input.clear()
    last_name_input.send_keys(last_name)

    # Clear prefilled Employee ID carefully
    emp_id_input.send_keys(Keys.CONTROL + "a")
    emp_id_input.send_keys(Keys.BACKSPACE)
    emp_id_input.send_keys(employee_id)

    logger.info("Employee details entered")
    logger.info("Employee save initiated")
    save_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
    save_btn.click()

    # Check for duplicate Employee ID error immediately
    time.sleep(1)
    err_msgs = driver.find_elements(By.XPATH, "//span[contains(@class, 'oxd-input-field-error-message')]")
    for err in err_msgs:
        if "already exists" in err.text.lower():
            logger.error("ERROR - Employee creation failed: Employee ID already exists")
            raise ValueError(f"Employee ID '{employee_id}' already exists. Please use a unique Employee ID.")

    # Wait for save confirmation (redirection to Personal Details)
    try:
        wait.until(EC.presence_of_element_located((By.XPATH, "//h6[text()='Personal Details']")))
        logger.info("Employee save completed")
    except TimeoutException:
        logger.warning("Personal Details header not detected immediately after save.")


def verify_employee(driver, wait, employee_id):
    """
    Navigates to Employee List, searches by Employee ID, and verifies creation.
    """
    logger.info("Employee verification started")
    try:
        emp_list_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[text()='Employee List']")))
        emp_list_tab.click()
    except Exception:
        logger.info("Tab click fallback: navigating directly to Employee List URL")
        driver.get(f"{config.BASE_URL}/web/index.php/pim/viewEmployeeList")

    search_input = wait.until(EC.visibility_of_element_located((By.XPATH, "//label[text()='Employee Id']/parent::div/following-sibling::div//input")))
    search_input.send_keys(Keys.CONTROL + "a")
    search_input.send_keys(Keys.BACKSPACE)
    search_input.send_keys(employee_id)

    search_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
    search_btn.click()
    time.sleep(2)  # Wait for table filter response

    rows = driver.find_elements(By.XPATH, "//div[@class='oxd-table-body']//div[@class='oxd-table-card']")
    verified = len(rows) > 0

    if verified:
        logger.info(f"Employee verified successfully - Found {len(rows)} matching record(s)")
    else:
        logger.error(f"ERROR - Employee verification failed for ID: {employee_id}")

    return verified


def extract_employee_data(driver, wait):
    """
    Extracts employee list table data from OrangeHRM PIM section.
    """
    logger.info("Extracting employee list data")
    try:
        reset_btn = driver.find_element(By.XPATH, "//button[normalize-space()='Reset']")
        reset_btn.click()
        time.sleep(2)
    except NoSuchElementException:
        pass

    cards = driver.find_elements(By.XPATH, "//div[@class='oxd-table-body']//div[@class='oxd-table-card']")
    extracted_employees = []

    for card in cards:
        cols = card.find_elements(By.XPATH, ".//div[@role='cell']")
        col_texts = [c.text.strip().replace("\n", " ") for c in cols]
        
        if len(col_texts) >= 4:
            emp_id = col_texts[1] if len(col_texts) > 1 and col_texts[1] else "N/A"
            first_name = col_texts[2] if len(col_texts) > 2 and col_texts[2] else "N/A"
            last_name = col_texts[3] if len(col_texts) > 3 and col_texts[3] else "N/A"
            job_title = col_texts[4] if len(col_texts) > 4 and col_texts[4] else "N/A"
            status = col_texts[5] if len(col_texts) > 5 and col_texts[5] else "N/A"

            extracted_employees.append({
                "employee_id": emp_id,
                "first_name": first_name,
                "last_name": last_name,
                "job_title": job_title,
                "employment_status": status
            })

    logger.info(f"Employee list extracted - Total records: {len(extracted_employees)}")
    return extracted_employees


def export_to_csv(employees_data):
    """
    Saves extracted employee records into a CSV file using Pandas.
    """
    try:
        if not employees_data:
            df = pd.DataFrame(columns=["Employee ID", "First Name", "Last Name", "Job Title", "Employment Status"])
        else:
            df = pd.DataFrame(employees_data)
            df.rename(columns={
                "employee_id": "Employee ID",
                "first_name": "First Name",
                "last_name": "Last Name",
                "job_title": "Job Title",
                "employment_status": "Employment Status"
            }, inplace=True)

        df.to_csv(config.CSV_FILE_PATH, index=False)
        logger.info(f"CSV file generated at {config.CSV_FILE_PATH}")
        return config.CSV_FILE_PATH
    except Exception as e:
        logger.error(f"ERROR - CSV export failed: {str(e)}")
        raise e


def logout(driver, wait):
    """
    Logs out from OrangeHRM.
    """
    try:
        user_dropdown = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='oxd-userdropdown-tab']")))
        user_dropdown.click()
        logout_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[text()='Logout']")))
        logout_link.click()
        wait.until(EC.visibility_of_element_located((By.NAME, "username")))
        logger.info("Logout successful")
    except Exception as e:
        logger.warning(f"Logout failed or skipped: {str(e)}")


def run_automation(username, password, first_name, last_name, employee_id, headless=None):
    """
    Main orchestration function for OrangeHRM RPA automation flow.
    """
    logger.info("Automation started")
    driver = None
    try:
        driver = setup_driver(headless=headless)
        wait = WebDriverWait(driver, config.WAIT_TIMEOUT)

        login(driver, wait, username, password)
        navigate_to_pim(driver, wait)
        add_employee(driver, wait, first_name, last_name, employee_id)
        verified = verify_employee(driver, wait, employee_id)

        if not verified:
            raise Exception(f"Employee with ID '{employee_id}' was not found after creation.")

        extracted_employees = extract_employee_data(driver, wait)
        csv_file = export_to_csv(extracted_employees)
        logout(driver, wait)

        logger.info("Automation completed")
        return {
            "success": True,
            "message": "Automation completed successfully.",
            "employee": {
                "first_name": first_name,
                "last_name": last_name,
                "employee_id": employee_id
            },
            "employees": extracted_employees,
            "csv_file": "data/employees.csv"
        }

    except ValueError as val_err:
        logger.error(f"ERROR - Validation/Business rule error: {str(val_err)}")
        return {
            "success": False,
            "message": str(val_err),
            "employee": {
                "first_name": first_name,
                "last_name": last_name,
                "employee_id": employee_id
            },
            "employees": [],
            "csv_file": None
        }
    except TimeoutException as time_err:
        logger.error(f"ERROR - Selenium Timeout Exception: {str(time_err)}")
        return {
            "success": False,
            "message": "Automation timed out while waiting for a webpage element. Please check your network or credentials.",
            "employee": {
                "first_name": first_name,
                "last_name": last_name,
                "employee_id": employee_id
            },
            "employees": [],
            "csv_file": None
        }
    except Exception as err:
        logger.error(f"ERROR - Unexpected automation error: {str(err)}")
        return {
            "success": False,
            "message": f"Automation failed: {str(err)}",
            "employee": {
                "first_name": first_name,
                "last_name": last_name,
                "employee_id": employee_id
            },
            "employees": [],
            "csv_file": None
        }
    finally:
        if driver:
            try:
                driver.quit()
                logger.info("Browser closed safely")
            except Exception:
                pass
