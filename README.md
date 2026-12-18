# Employee Management System

A Flask web application for managing employee records through a clean HR portal: login, add, view, edit and delete employees, search, department views, and a salary statistics dashboard. Data is stored in a CSV file.

## Features

- **Admin login** with a hashed password; credentials come from environment variables, not the source code
- **Add, view, edit and delete** employee records (10 fields: ID, name, gender, department, designation, salary, phone, email, address, joining date)
- **Input validation:** required fields, positive numeric salary, email and phone format, and duplicate employee IDs are blocked, with clear error messages and the entered values kept on the form
- **Safe delete:** delete works only through a POST request with a confirmation prompt
- **Search** by employee ID or name
- **Employee profile** pages and **department-wise** views (HR, IT, Finance, Sales, Marketing)
- **Dashboard and statistics:** total employees, number of departments, and highest, lowest and average salary
- Every page is protected; logged-out users are redirected to the login page

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3 |
| Web framework | Flask, Jinja2 templates |
| Frontend | HTML5, CSS3 |
| Storage | CSV (Python `csv` module) |
| Security | Werkzeug password hashing, session cookies (HttpOnly, SameSite) |

## Project Structure

```
EMS/
├── app.py                  Flask routes, validation and CSV handling
├── employees.csv           created automatically on first run
├── static/
│   ├── style.css
│   └── images/logo.png
└── templates/              11 pages
    ├── login.html          home.html          dashboard.html
    ├── add_employee.html   view_employees.html  edit_employee.html
    ├── employee_profile.html  search_employee.html  departments.html
    └── statistics.html     about.html
```

## Getting Started

```bash
git clone https://github.com/bintabinty/Employee-Management-System.git
cd Employee-Management-System/EMS_V3/EMS
pip install flask
```

Set the admin password and a secret key, then run the app.

**Windows (PowerShell)**
```powershell
$env:ADMIN_PASSWORD="choose-a-strong-password"
$env:SECRET_KEY="any-long-random-text"
python app.py
```

**macOS / Linux**
```bash
export ADMIN_PASSWORD="choose-a-strong-password"
export SECRET_KEY="any-long-random-text"
python app.py
```

Open **http://127.0.0.1:5000** and sign in with username `admin` and the password you set.

If `ADMIN_PASSWORD` is not set, the app prints a temporary random password in the terminal when it starts. You can change the username with `ADMIN_USERNAME`. Set `FLASK_DEBUG=1` only for local development.

## Screenshots

Add two or three images here, for example the login page, the employee list and the dashboard:

```
![Login](images/login.png)
![Employees](images/employees.png)
![Dashboard](images/dashboard.png)
```

## How It Works

1. The admin signs in; the password is checked against a salted hash.
2. Each route reads the CSV, applies the action (add, edit, delete, search) and writes it back.
3. The dashboard and statistics pages calculate their numbers from the CSV every time they open.

## Limitations

- CSV storage suits a small demo; SQLite or MySQL would be the natural next step.
- A single admin account, with no CSRF tokens, so it is intended for learning and local use.

## Future Improvements

- Move storage to SQLite and add a REST API
- Multiple users and roles (admin and viewer)
- CSRF protection (Flask-WTF), pagination and CSV export

## Author

**Binty Biju**: [LinkedIn](https://www.linkedin.com/in/binty-biju-443004285) | [GitHub](https://github.com/bintabinty)
