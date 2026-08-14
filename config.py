import os

# Base Configuration
BASE_URL = "https://opensource-demo.orangehrmlive.com"
WAIT_TIMEOUT = 30
HEADLESS = False


# Base Directory Setup
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
SCREENSHOTS_DIR = os.path.join(BASE_DIR, "screenshots")

# File Paths
CSV_FILE_PATH = os.path.join(DATA_DIR, "employees.csv")
LOG_FILE_PATH = os.path.join(LOGS_DIR, "automation.log")

# Ensure required directories exist
for directory in [DATA_DIR, LOGS_DIR, SCREENSHOTS_DIR]:
    os.makedirs(directory, exist_ok=True)
