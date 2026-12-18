import csv
import os
import re
import secrets
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# ---------------------------
# Configuration (no secrets in the source code)
#   SECRET_KEY      - signs the session cookie
#   ADMIN_USERNAME  - defaults to "admin"
#   ADMIN_PASSWORD  - if not set, a random password is generated and printed at startup
# ---------------------------
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
_admin_password = os.environ.get("ADMIN_PASSWORD")
if not _admin_password:
    _admin_password = secrets.token_urlsafe(8)
    print(f"[EMS] No ADMIN_PASSWORD set. Temporary login -> {ADMIN_USERNAME} / {_admin_password}")
ADMIN_PASSWORD_HASH = generate_password_hash(_admin_password)

CSV_FILE = "employees.csv"
HEADER = ["ID", "Name", "Gender", "Department", "Designation",
          "Salary", "Phone", "Email", "Address", "Joining Date"]
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------------------------
# CSV helpers
# ---------------------------
def ensure_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="") as file:
            csv.writer(file).writerow(HEADER)


def read_employees():
    ensure_csv()
    with open(CSV_FILE, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)                      # skip header
        return [row for row in reader if len(row) == len(HEADER)]


def write_employees(employees):
    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(HEADER)
        writer.writerows(employees)


def find_employee(emp_id):
    return next((row for row in read_employees() if row[0] == emp_id), None)


def compute_stats(employees):
    salaries = []
    for row in employees:
        try:
            salaries.append(float(row[5]))
        except ValueError:
            continue                            # ignore a malformed salary value
    return {
        "total": len(employees),
        "departments": len({row[3] for row in employees}),
        "highest": max(salaries) if salaries else 0,
        "lowest": min(salaries) if salaries else 0,
        "average": round(sum(salaries) / len(salaries), 2) if salaries else 0,
    }


def validate_employee(form):
    """Return (employee_row, error_message). error_message is None when valid."""
    row = [form.get(key, "").strip() for key in
           ["id", "name", "gender", "department", "designation",
            "salary", "phone", "email", "address", "joining"]]
    if not all(row[:6]) or not row[9]:
        return row, "ID, name, gender, department, designation, salary and joining date are required."
    try:
        if float(row[5]) < 0:
            raise ValueError
    except ValueError:
        return row, "Salary must be a positive number."
    if row[6] and not re.fullmatch(r"[0-9+\-\s]{7,15}", row[6]):
        return row, "Phone number looks invalid."
    if row[7] and not EMAIL_PATTERN.match(row[7]):
        return row, "Email address looks invalid."
    return row, None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# ---------------------------
# Login / Logout
# ---------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session.clear()
            session["user"] = username
            return redirect(url_for("home"))
        return render_template("login.html", error="Invalid Username or Password")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------
# Pages
# ---------------------------
@app.route("/home")
@login_required
def home():
    return render_template("home.html")


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", **compute_stats(read_employees()))


@app.route("/statistics")
@login_required
def statistics():
    return render_template("statistics.html", **compute_stats(read_employees()))


@app.route("/about")
@login_required
def about():
    return render_template("about.html")


# ---------------------------
# Employees
# ---------------------------
@app.route("/view")
@login_required
def view_employees():
    return render_template("view_employees.html", employees=read_employees())


@app.route("/search", methods=["GET", "POST"])
@login_required
def search_employee():
    employees = []
    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip().lower()
        employees = [row for row in read_employees()
                     if keyword in row[0].lower() or keyword in row[1].lower()]
    return render_template("search_employee.html", employees=employees)


@app.route("/profile/<emp_id>")
@login_required
def employee_profile(emp_id):
    return render_template("employee_profile.html", employee=find_employee(emp_id))


@app.route("/department/<dept>")
@login_required
def department(dept):
    employees = [row for row in read_employees() if row[3] == dept]
    return render_template("departments.html", employees=employees, department=dept)


@app.route("/add", methods=["GET", "POST"])
@login_required
def add_employee():
    if request.method == "POST":
        employee, error = validate_employee(request.form)
        if not error and find_employee(employee[0]):
            error = f"Employee ID {employee[0]} already exists."
        if error:
            return render_template("add_employee.html", error=error, form=request.form)
        employees = read_employees()
        employees.append(employee)
        write_employees(employees)
        return redirect(url_for("home"))
    return render_template("add_employee.html")


@app.route("/edit/<emp_id>", methods=["GET", "POST"])
@login_required
def edit_employee(emp_id):
    current = find_employee(emp_id)
    if current is None:
        return render_template("edit_employee.html", employee=None), 404
    if request.method == "POST":
        updated, error = validate_employee(request.form)
        if not error and updated[0] != emp_id and find_employee(updated[0]):
            error = f"Employee ID {updated[0]} already exists."
        if error:
            return render_template("edit_employee.html", employee=current, error=error)
        write_employees([updated if row[0] == emp_id else row for row in read_employees()])
        return redirect(url_for("view_employees"))
    return render_template("edit_employee.html", employee=current)


@app.route("/delete/<emp_id>", methods=["POST"])          # POST only: a link or crawler can no longer delete data
@login_required
def delete_employee(emp_id):
    write_employees([row for row in read_employees() if row[0] != emp_id])
    return redirect(url_for("view_employees"))


if __name__ == "__main__":
    ensure_csv()
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
