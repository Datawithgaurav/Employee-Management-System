from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
import re
from decimal import Decimal, InvalidOperation
from datetime import date
from config import Config
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config.from_object(Config)

# Ensure Flask sessions use the secret configured in config.py.
# Config should define SECRET_KEY and keep it private.
if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing. Add SECRET_KEY to config.py.")


# -------------------- DATABASE --------------------

def get_db_connection():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME
    )


# -------------------- VALIDATION --------------------

def validate_employee_form(form):
    """Validate required fields; Address, Gender and Salary are optional."""

    employee_name = form.get("EmployeeName", "").strip()
    email = form.get("Email", "").strip()
    mobile = form.get("MobileNumber", "").strip()
    department = form.get("Department", "").strip()
    designation = form.get("Designation", "").strip()
    joining_date = form.get("JoiningDate", "").strip()
    address = form.get("Address", "").strip() or None
    gender = form.get("Gender", "").strip() or None
    salary_text = form.get("Salary", "").strip()

    if not re.fullmatch(r"[A-Za-z ]{2,60}", employee_name):
        return None, "Employee name must contain 2-60 letters and spaces."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return None, "Please enter a valid email address."

    if not re.fullmatch(r"[0-9]{10}", mobile):
        return None, "Mobile number must contain exactly 10 digits."

    if not department:
        return None, "Department is required."

    if not designation or len(designation) > 100:
        return None, "Please enter a valid designation (maximum 100 characters)."

    try:
        date.fromisoformat(joining_date)
    except (TypeError, ValueError):
        return None, "Please enter a valid joining date."

    if address is not None and len(address) > 255:
        return None, "Address cannot exceed 255 characters."

    if gender is not None and gender not in ("Male", "Female", "Other"):
        return None, "Please select a valid gender."

    salary = None
    if salary_text:
        try:
            salary = Decimal(salary_text)
            if not salary.is_finite() or salary <= 0 or salary > Decimal("100000000"):
                return None, "Salary must be greater than zero and within the allowed limit."
        except (InvalidOperation, ValueError):
            return None, "Please enter a valid salary."

    employee_data = (
        employee_name,
        email,
        mobile,
        department,
        designation,
        joining_date,
        address,
        gender,
        salary
    )
    return employee_data, None


def check_duplicate_employee(cursor, email, mobile, employee_id=None):
    query = """
        SELECT Id, Email, MobileNumber
        FROM Employees
        WHERE IsDeleted = FALSE
          AND (LOWER(Email) = LOWER(%s) OR MobileNumber = %s)
    """
    values = [email, mobile]

    if employee_id is not None:
        query += " AND Id <> %s"
        values.append(employee_id)

    cursor.execute(query, tuple(values))
    duplicate = cursor.fetchone()

    if duplicate:
        if duplicate["Email"].lower() == email.lower():
            return "This email address is already registered."
        if duplicate["MobileNumber"] == mobile:
            return "This mobile number is already registered."

    return None


def login_required():
    return "user_id" in session


# -------------------- WEB ROUTES --------------------

@app.route("/")
def home():
    if login_required():
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identifier = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not identifier or not password:
            return "Email/Username and password are required.", 400

        connection = None
        cursor = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT Id, Username, Email, PasswordHash, IsActive, Role
                FROM Users
                WHERE (Email = %s OR Username = %s) AND IsActive = TRUE
                LIMIT 1
                """,
                (identifier, identifier)
            )
            user = cursor.fetchone()

            if user and check_password_hash(user["PasswordHash"], password):
                session.clear()
                session["user_id"] = user["Id"]
                session["username"] = user["Username"]
                session["role"] = user["Role"]
                return redirect(url_for("dashboard"))

            return "Invalid username/email or password.", 401

        except mysql.connector.Error:
            app.logger.exception("Database error during login")
            return "Unable to process login right now. Please try again.", 500
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if not login_required():
        return redirect(url_for("login"))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                COUNT(*) AS TotalEmployees,
                COALESCE(SUM(Salary), 0) AS TotalSalary,
                COALESCE(AVG(Salary), 0) AS AverageSalary
            FROM Employees
            WHERE IsDeleted = FALSE
        """)
        stats = cursor.fetchone()
        stats["ActiveEmployees"] = stats["TotalEmployees"]

        cursor.execute("""
            SELECT COUNT(*) AS DeletedEmployees
            FROM Employees
            WHERE IsDeleted = TRUE
        """)
        deleted = cursor.fetchone()

        cursor.execute("""
            SELECT Department,
                   COUNT(*) AS EmployeeCount,
                   COALESCE(SUM(Salary), 0) AS DepartmentSalary
            FROM Employees
            WHERE IsDeleted = FALSE
            GROUP BY Department
            ORDER BY EmployeeCount DESC
        """)
        department_data = cursor.fetchall()

        cursor.execute("""
            SELECT Id, EmployeeName, Department, Designation, Salary
            FROM Employees
            WHERE IsDeleted = FALSE
            ORDER BY Id DESC
            LIMIT 5
        """)
        recent_employees = cursor.fetchall()

        return render_template(
            "dashboard.html",
            username=session["username"],
            stats=stats,
            deleted=deleted,
            department_data=department_data,
            recent_employees=recent_employees
        )
    except mysql.connector.Error:
        app.logger.exception("Database error loading dashboard")
        return "Unable to load dashboard. Please try again.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/add_employee", methods=["GET", "POST"])
def add_employee():
    if not login_required():
        return redirect(url_for("login"))

    if request.method == "POST":
        employee_data, error = validate_employee_form(request.form)
        if error:
            return f"<h2>Validation Error</h2><p>{error}</p><a href='/add_employee'>Go Back</a>", 400

        connection = None
        cursor = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            duplicate_error = check_duplicate_employee(
                cursor, employee_data[1], employee_data[2]
            )
            if duplicate_error:
                return f"<h2>Duplicate Entry</h2><p>{duplicate_error}</p><a href='/add_employee'>Go Back</a>", 409

            cursor.execute("""
                INSERT INTO Employees
                (EmployeeName, Email, MobileNumber, Department, Designation,
                 JoiningDate, Address, Gender, Salary)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, employee_data)
            connection.commit()
            return """
                <h2>Employee Added Successfully!</h2>
                <a href="/employees">View Employee List</a><br><br>
                <a href="/add_employee">Add Another Employee</a><br><br>
                <a href="/dashboard">Go to Dashboard</a>
            """
        except mysql.connector.Error:
            if connection:
                connection.rollback()
            app.logger.exception("Database error adding employee")
            return "Unable to add employee. Please check the data and try again.", 500
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

    return render_template("add_employee.html")


@app.route("/employees")
def employee_list():
    if not login_required():
        return redirect(url_for("login"))

    search = request.args.get("search", "").strip()
    department = request.args.get("department", "").strip()
    sort = request.args.get("sort", "newest")

    sort_options = {
        "newest": "Id DESC",
        "oldest": "Id ASC",
        "salary_high": "Salary DESC",
        "salary_low": "Salary ASC",
        "name_az": "EmployeeName ASC"
    }

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT DISTINCT Department
            FROM Employees
            WHERE IsDeleted = FALSE
            ORDER BY Department
        """)
        departments = [row["Department"] for row in cursor.fetchall() if row["Department"]]

        query = """
            SELECT Id, EmployeeName, Email, MobileNumber,
                   Department, Designation, JoiningDate, Salary
            FROM Employees
            WHERE IsDeleted = FALSE
        """
        values = []

        if search:
            query += """
                AND (EmployeeName LIKE %s OR Email LIKE %s OR MobileNumber LIKE %s)
            """
            search_value = f"%{search}%"
            values.extend([search_value, search_value, search_value])

        if department:
            query += " AND Department = %s"
            values.append(department)

        query += " ORDER BY " + sort_options.get(sort, "Id DESC")
        cursor.execute(query, tuple(values))
        employees = cursor.fetchall()

        return render_template(
            "employee_list.html",
            employees=employees,
            departments=departments,
            search=search,
            selected_department=department,
            selected_sort=sort
        )
    except mysql.connector.Error:
        app.logger.exception("Database error loading employee list")
        return "Unable to load employee list. Please try again.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/view_employee/<int:employee_id>")
def view_employee(employee_id):
    if not login_required():
        return redirect(url_for("login"))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT Id, EmployeeName, Email, MobileNumber, Department,
                   Designation, JoiningDate, Address, Gender, Salary
            FROM Employees
            WHERE Id = %s AND IsDeleted = FALSE
        """, (employee_id,))
        employee = cursor.fetchone()

        if not employee:
            return "Employee not found.", 404

        return render_template("view_employee.html", employee=employee)
    except mysql.connector.Error:
        app.logger.exception("Database error viewing employee")
        return "Unable to retrieve employee details.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/edit_employee/<int:employee_id>", methods=["GET", "POST"])
def edit_employee(employee_id):
    if not login_required():
        return redirect(url_for("login"))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM Employees
            WHERE Id = %s AND IsDeleted = FALSE
        """, (employee_id,))
        employee = cursor.fetchone()

        if not employee:
            return "Employee not found.", 404

        if request.method == "POST":
            employee_data, error = validate_employee_form(request.form)
            if error:
                return f"<h2>Validation Error</h2><p>{error}</p><a href='/edit_employee/{employee_id}'>Go Back</a>", 400

            duplicate_error = check_duplicate_employee(
                cursor, employee_data[1], employee_data[2], employee_id
            )
            if duplicate_error:
                return f"<h2>Duplicate Entry</h2><p>{duplicate_error}</p><a href='/edit_employee/{employee_id}'>Go Back</a>", 409

            cursor.execute("""
                UPDATE Employees
                SET EmployeeName = %s, Email = %s, MobileNumber = %s,
                    Department = %s, Designation = %s, JoiningDate = %s,
                    Address = %s, Gender = %s, Salary = %s
                WHERE Id = %s AND IsDeleted = FALSE
            """, employee_data + (employee_id,))
            connection.commit()
            return redirect(url_for("employee_list"))

        return render_template("edit_employee.html", employee=employee)

    except mysql.connector.Error:
        if connection:
            connection.rollback()
        app.logger.exception("Database error editing employee")
        return "Unable to update employee. Please try again.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/delete_employee/<int:employee_id>", methods=["POST"])
def delete_employee(employee_id):
    if not login_required():
        return redirect(url_for("login"))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE Employees
            SET IsDeleted = TRUE
            WHERE Id = %s AND IsDeleted = FALSE
        """, (employee_id,))
        connection.commit()

        if cursor.rowcount == 0:
            return "Employee not found or already deleted.", 404

        return redirect(url_for("employee_list"))
    except mysql.connector.Error:
        if connection:
            connection.rollback()
        app.logger.exception("Database error deleting employee")
        return "Unable to delete employee. Please try again.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/deleted_employees")
def deleted_employees():
    if not login_required():
        return redirect(url_for("login"))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT *
            FROM Employees
            WHERE IsDeleted = TRUE
            ORDER BY Id DESC
        """)
        employees = cursor.fetchall()
        return render_template("deleted_employees.html", employees=employees)
    except mysql.connector.Error:
        app.logger.exception("Database error loading deleted employees")
        return "Unable to load deleted employees.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/restore_employee/<int:employee_id>", methods=["POST"])
def restore_employee(employee_id):
    if not login_required():
        return redirect(url_for("login"))

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT Id, Email, MobileNumber
            FROM Employees
            WHERE Id = %s AND IsDeleted = TRUE
        """, (employee_id,))
        employee = cursor.fetchone()

        if not employee:
            return "Deleted employee not found.", 404

        cursor.execute("""
            SELECT Id
            FROM Employees
            WHERE IsDeleted = FALSE
              AND (LOWER(Email) = LOWER(%s) OR MobileNumber = %s)
            LIMIT 1
        """, (employee["Email"], employee["MobileNumber"]))

        if cursor.fetchone():
            return """
                <h2>Cannot Restore Employee</h2>
                <p>Email or mobile number is already used by an active employee.</p>
                <a href="/deleted_employees">Go Back</a>
            """, 409

        cursor.execute("""
            UPDATE Employees
            SET IsDeleted = FALSE
            WHERE Id = %s AND IsDeleted = TRUE
        """, (employee_id,))
        connection.commit()
        return redirect(url_for("deleted_employees"))

    except mysql.connector.Error:
        if connection:
            connection.rollback()
        app.logger.exception("Database error restoring employee")
        return "Unable to restore employee.", 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# -------------------- REST API REGISTRATION --------------------
# api_routes.py must define a Flask Blueprint named `api`.
try:
    from api_routes import api
    app.register_blueprint(api)
except ImportError:
    # The web application can still run before api_routes.py is added.
    app.logger.warning("api_routes.py not found; REST API routes are not registered.")


if __name__ == "__main__":
    app.run(debug=True)
