import os
import csv
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "employee123"

CSV_FILE = "employees.csv"

# Create CSV file if it doesn't exist
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "ID",
            "Name",
            "Gender",
            "Department",
            "Designation",
            "Salary",
            "Phone",
            "Email",
            "Address",
            "Joining Date"
        ])


# ---------------------------
# Login
# ---------------------------
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["user"] = username
            return redirect(url_for("home"))

        return render_template("login.html", error="Invalid Username or Password")

    return render_template("login.html")


# ---------------------------
# Home Page
# ---------------------------
@app.route("/home")
def home():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("home.html")


# ---------------------------
# Dashboard
# ---------------------------
# ---------------------------
# Dashboard
# ---------------------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    total = 0
    salaries = []
    department_set = set()

    with open(CSV_FILE, "r") as file:

        reader = csv.reader(file)

        next(reader)

        for row in reader:

            total += 1

            department_set.add(row[3])

            salaries.append(float(row[5]))

    departments = len(department_set)

    if salaries:
        highest = max(salaries)
        lowest = min(salaries)
        average = round(sum(salaries) / len(salaries), 2)
    else:
        highest = 0
        lowest = 0
        average = 0

    return render_template(
        "dashboard.html",
        total=total,
        departments=departments,
        highest=highest,
        lowest=lowest,
        average=average
    )
# ---------------------------
# Search Employee
# ---------------------------
@app.route("/search", methods=["GET", "POST"])
def search_employee():

    if "user" not in session:
        return redirect(url_for("login"))

    employees = []

    if request.method == "POST":

        keyword = request.form["keyword"].lower()

        with open(CSV_FILE, "r") as file:

            reader = csv.reader(file)

            next(reader)

            for row in reader:

                if (keyword in row[0].lower()) or (keyword in row[1].lower()):
                    employees.append(row)

    return render_template(
        "search_employee.html",
        employees=employees
    )
# ---------------------------
# Employee Profile
# ---------------------------
@app.route("/profile/<emp_id>")
def employee_profile(emp_id):

    if "user" not in session:
        return redirect(url_for("login"))

    employee = None

    with open(CSV_FILE, "r") as file:

        reader = csv.reader(file)

        next(reader)

        for row in reader:

            if row[0] == emp_id:

                employee = row

                break

    return render_template(
        "employee_profile.html",
        employee=employee
    )
# ---------------------------
# Department Wise Employees
# ---------------------------
@app.route("/department/<dept>")
def department(dept):

    if "user" not in session:
        return redirect(url_for("login"))

    employees = []

    with open(CSV_FILE, "r") as file:

        reader = csv.reader(file)

        next(reader)

        for row in reader:

            if row[3] == dept:
                employees.append(row)

    return render_template(
        "departments.html",
        employees=employees,
        department=dept
    )
# ---------------------------
# Statistics
# ---------------------------
@app.route("/statistics")
def statistics():

    if "user" not in session:
        return redirect(url_for("login"))

    total = 0
    salaries = []
    department_set = set()

    with open(CSV_FILE, "r") as file:

        reader = csv.reader(file)

        next(reader)

        for row in reader:

            total += 1
            department_set.add(row[3])
            salaries.append(float(row[5]))

    departments = len(department_set)

    if salaries:
        highest = max(salaries)
        lowest = min(salaries)
        average = round(sum(salaries) / len(salaries), 2)
    else:
        highest = 0
        lowest = 0
        average = 0

    return render_template(
        "statistics.html",
        total=total,
        departments=departments,
        highest=highest,
        lowest=lowest,
        average=average
    )
# ---------------------------
# Add Employee
# ---------------------------
@app.route("/add", methods=["GET", "POST"])
def add_employee():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        emp_id = request.form["id"]
        name = request.form["name"]
        gender = request.form["gender"]
        department = request.form["department"]
        designation = request.form["designation"]
        salary = request.form["salary"]
        phone = request.form["phone"]
        email = request.form["email"]
        address = request.form["address"]
        joining = request.form["joining"]

        with open(CSV_FILE, "a", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                emp_id,
                name,
                gender,
                department,
                designation,
                salary,
                phone,
                email,
                address,
                joining
            ])

        return redirect(url_for("home"))

    return render_template("add_employee.html")


# ---------------------------
# View Employees
# ---------------------------
@app.route("/view")
def view_employees():

    if "user" not in session:
        return redirect(url_for("login"))

    employees = []

    with open(CSV_FILE, "r") as file:
        reader = csv.reader(file)

        # Skip the header row
        next(reader)

        # Read all employees
        for row in reader:
            employees.append(row)

    return render_template(
        "view_employees.html",
        employees=employees
    )


# ---------------------------
# Edit Employee
# ---------------------------
@app.route("/edit/<emp_id>", methods=["GET", "POST"])
def edit_employee(emp_id):

    if "user" not in session:
        return redirect(url_for("login"))

    # Update Employee
    if request.method == "POST":

        updated_employee = [
            request.form["id"],
            request.form["name"],
            request.form["gender"],
            request.form["department"],
            request.form["designation"],
            request.form["salary"],
            request.form["phone"],
            request.form["email"],
            request.form["address"],
            request.form["joining"]
        ]

        employees = []

        with open(CSV_FILE, "r") as file:
            reader = csv.reader(file)

            header = next(reader)

            for row in reader:

                if row[0] == emp_id:
                    employees.append(updated_employee)
                else:
                    employees.append(row)

        with open(CSV_FILE, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow(header)
            writer.writerows(employees)

        return redirect(url_for("view_employees"))

    # Display Employee Details
    employee = None

    with open(CSV_FILE, "r") as file:
        reader = csv.reader(file)

        next(reader)

        for row in reader:

            if row[0] == emp_id:
                employee = row
                break

    return render_template(
        "edit_employee.html",
        employee=employee
    )
# ---------------------------
# Delete Employee
# ---------------------------
@app.route("/delete/<emp_id>")
def delete_employee(emp_id):

    if "user" not in session:
        return redirect(url_for("login"))

    employees = []

    with open(CSV_FILE, "r") as file:

        reader = csv.reader(file)

        header = next(reader)

        for row in reader:

            # Keep all employees except the one to delete
            if row[0] != emp_id:
                employees.append(row)

    with open(CSV_FILE, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow(header)
        writer.writerows(employees)

    return redirect(url_for("view_employees"))
@app.route("/about")
def about():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("about.html")


# ---------------------------
# Logout
# ---------------------------
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# ---------------------------
# Run Application
# ---------------------------
if __name__ == "__main__":
    app.run(debug=True)