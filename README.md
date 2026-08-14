# Dashboard-Driven RPA Automation using Python, Flask, and Selenium

A complete end-to-end Dashboard-Driven Robotic Process Automation (RPA) application built using **Python**, **Flask**, **Selenium WebDriver**, and **Pandas**. 

This application allows users to enter target website credentials and new employee information into a web dashboard, triggering automated employee creation, verification, data extraction, and CSV generation on the OrangeHRM demo application (`https://opensource-demo.orangehrmlive.com`).

---

## 📌 Features

- **Interactive Web Dashboard:** Clean, responsive UI for entering OrangeHRM credentials and employee details.
- **Dynamic Credential Handling:** Pass credentials dynamically from form inputs—no hardcoded passwords inside Selenium scripts.
- **Modular RPA Automation Pipeline:** Modular Selenium workflow covering login, navigation, employee addition, verification, data scraping, CSV export, and clean logout.
- **Explicit Wait Strategy:** Standardized use of `WebDriverWait` and `expected_conditions` (EC) for element visibility, clickability, and page transitions.
- **Employee Verification:** Automatic search and verification of newly created records inside OrangeHRM Employee List.
- **Data Scraping & CSV Export:** Scrapes visible employee list table records into structured dictionaries and exports to `data/employees.csv` using Pandas.
- **Robust Exception Handling & Logging:** Catches timeouts, bad credentials, duplicate IDs, and UI failures. Saves structured logs with timestamps to `logs/automation.log`.
- **Headless Mode Support:** Optional toggle to run Chrome browser in visible or headless mode.

---

## 🛠️ Technology Stack

- **Backend:** Python 3.12, Flask
- **Browser Automation:** Selenium WebDriver (Chrome)
- **Data Export & Processing:** Pandas
- **Frontend:** HTML5, Modern CSS (Glassmorphism, Flexbox/Grid), JavaScript (Vanilla)
- **Logging:** Python `logging` module

---

## 📁 Project Structure

```text
rpa-orangehrm-automation/
│
├── app.py                  # Flask Web Backend & API Routes
├── automation.py           # Selenium RPA Automation Logic
├── config.py               # Application Configuration & Paths
├── requirements.txt        # Python Dependencies
├── README.md               # Documentation
├── .gitignore              # Git Ignore Configuration
│
├── templates/
│   └── index.html          # Dashboard HTML Interface
│
├── static/
│   └── style.css           # Dashboard CSS Styling
│
├── data/
│   └── .gitkeep            # Output CSV Storage (employees.csv)
│
├── logs/
│   └── .gitkeep            # Log File Storage (automation.log)
│
└── screenshots/
    └── .gitkeep            # Screenshot Directory
```

---

## 🚀 Installation Instructions

### 1. Clone Repository
```bash
git clone <repository-url>
cd rpa-orangehrm-automation
```

### 2. Create and Activate Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Application
```bash
python app.py
```

Open your browser and navigate to: `http://127.0.0.1:5000`

---

## 💡 How to Use

1. **Enter OrangeHRM Login Details:**
   - **Username:** `Admin` (default demo user)
   - **Password:** `admin123` (default demo password)
2. **Enter Employee Details:**
   - **First Name:** e.g. `Payal`
   - **Last Name:** e.g. `Yadav`
   - **Employee ID:** e.g. `EMP1001` (Ensure it is a unique ID)
3. **Configure Options:**
   - Leave checkbox unchecked for visible browser demonstration, or check **Headless Mode** for background run.
4. **Click "RUN AUTOMATION":**
   - The application displays an "Automation in progress..." state while Selenium automates OrangeHRM.
5. **Review Dashboard Results:**
   - View success/failure status message.
   - Inspect newly created employee summary.
   - Preview extracted OrangeHRM employee list table.
   - Download the generated `employees.csv` file directly from the link provided.
6. **Check Logs:**
   - Detailed logs are stored at `logs/automation.log`.

---

## 🔄 Automation Workflow

```text
USER (Dashboard)
  │
  ├─► Form Data Submitted (Username, Password, Employee Details)
  │
Flask Backend (app.py)
  │
  └─► Triggers run_automation() (automation.py)
        │
        ├─► setup_driver() -> Launches Chrome
        ├─► login() -> Authenticates on OrangeHRM
        ├─► navigate_to_pim() -> Opens PIM Module
        ├─► add_employee() -> Enters & saves employee details
        ├─► verify_employee() -> Searches employee list by ID
        ├─► extract_employee_data() -> Scrapes employee table
        ├─► export_to_csv() -> Exports records to data/employees.csv
        ├─► logout() -> Logs out from OrangeHRM
        └─► driver.quit() -> Safely closes browser
  │
Flask Backend
  │
  └─► Renders results on Dashboard
```

---

## 🛡️ Error Handling

- **Invalid Credentials:** Detects authentication failure alert and returns friendly warning to dashboard.
- **Duplicate Employee ID:** Catches `"Employee Id already exists"` DOM alert and stops automation safely.
- **Page Load Timeouts:** Handles network latency and missing elements via `TimeoutException`.
- **Browser Cleanup:** `driver.quit()` is guaranteed to run inside `finally:` block, preventing orphaned processes.

---

## 📷 Screenshots

*Placeholder sections for project screenshots:*

### Dashboard Before Automation
```text
[Add screenshot: screenshots/dashboard-before.png]
```

### Dashboard After Automation
```text
[Add screenshot: screenshots/dashboard-after.png]
```

### OrangeHRM Employee Creation
```text
[Add screenshot: screenshots/orangehrm-creation.png]
```

### CSV Output File
```text
[Add screenshot: screenshots/csv-output.png]
```
