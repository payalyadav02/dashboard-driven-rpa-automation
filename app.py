import os
from flask import Flask, render_template, request, jsonify, send_file
import config
from automation import run_automation

app = Flask(__name__)
app.config['SECRET_KEY'] = 'orangehrm-rpa-secret-key-2026'

@app.route("/", methods=["GET", "POST"])
def index():
    """
    Renders the RPA dashboard on GET request and handles standard form submissions on POST.
    """
    if request.method == "POST":
        # Handle regular form POST request if submitted without JS
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        employee_id = request.form.get("employee_id", "").strip()
        headless_mode = request.form.get("headless") == "on"

        if not all([username, password, first_name, last_name, employee_id]):
            result = {
                "success": False,
                "message": "All fields are required. Please fill in all details.",
                "employee": {"first_name": first_name, "last_name": last_name, "employee_id": employee_id},
                "employees": [],
                "csv_file": None
            }
            return render_template("index.html", result=result, form_data=request.form)

        result = run_automation(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            employee_id=employee_id,
            headless=headless_mode
        )
        return render_template("index.html", result=result, form_data=request.form)

    # Initial GET view
    return render_template("index.html", result=None, form_data={})


@app.route("/api/run-automation", methods=["POST"])
def api_run_automation():
    """
    API endpoint for interactive AJAX submission from the dashboard.
    """
    data = request.get_json() or request.form

    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    first_name = data.get("first_name", "").strip()
    last_name = data.get("last_name", "").strip()
    employee_id = data.get("employee_id", "").strip()
    headless_mode = bool(data.get("headless", False))

    if not all([username, password, first_name, last_name, employee_id]):
        return jsonify({
            "success": False,
            "message": "All input fields are required. Please complete the form before submitting.",
            "employee": {"first_name": first_name, "last_name": last_name, "employee_id": employee_id},
            "employees": [],
            "csv_file": None
        }), 400

    result = run_automation(
        username=username,
        password=password,
        first_name=first_name,
        last_name=last_name,
        employee_id=employee_id,
        headless=headless_mode
    )

    return jsonify(result)


@app.route("/download-csv", methods=["GET"])
def download_csv():
    """
    Allows user to download the generated CSV file.
    """
    if os.path.exists(config.CSV_FILE_PATH):
        return send_file(config.CSV_FILE_PATH, as_attachment=True, download_name="employees.csv")
    return jsonify({"error": "CSV file not found. Run automation first."}), 404


@app.route("/logs", methods=["GET"])
def get_logs():
    """
    Returns latest automation logs.
    """
    if os.path.exists(config.LOG_FILE_PATH):
        with open(config.LOG_FILE_PATH, "r") as f:
            lines = f.readlines()
        return jsonify({"logs": lines[-50:]})
    return jsonify({"logs": ["No logs recorded yet."]})


if __name__ == "__main__":
    print("Starting OrangeHRM RPA Automation Dashboard on http://127.0.0.1:5000 ...")
    app.run(host="127.0.0.1", port=5000, debug=True)
