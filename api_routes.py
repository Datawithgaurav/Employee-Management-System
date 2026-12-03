from flask import Blueprint, request, jsonify, session
from werkzeug.security import check_password_hash
import mysql.connector

api = Blueprint("employee_api", __name__, url_prefix="/api")

def db():
    from app import get_db_connection
    return get_db_connection()

def as_json(row):
    if row is None:
        return None
    result = dict(row)
    for k, v in result.items():
        if hasattr(v, "isoformat"):
            result[k] = v.isoformat()
        elif v is not None and v.__class__.__name__ == "Decimal":
            result[k] = float(v)
    return result

def authenticated():
    return "user_id" in session

@api.route("/Login", methods=["POST"])
def login_api():
    data = request.get_json(silent=True) or {}
    email, password = str(data.get("email", "")).strip(), str(data.get("password", ""))
    if not email or not password:
        return jsonify(success=False, message="Email and password are required."), 400
    con = db()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM Users WHERE Email=%s AND IsActive=TRUE", (email,))
        user = cur.fetchone()
    finally:
        cur.close()
        con.close()
    if not user or not check_password_hash(user["PasswordHash"], password):
        return jsonify(success=False, message="Invalid email or password."), 401
    session["user_id"], session["username"], session["role"] = user["Id"], user["Username"], user["Role"]
    return jsonify(success=True, message="Login successful.", user={
        "id": user["Id"], "username": user["Username"], "email": user["Email"], "role": user["Role"]
    }), 200

@api.route("/Employee/GetAllEmployees", methods=["GET"])
def get_all_employees():
    if not authenticated():
        return jsonify(success=False, message="Authentication required."), 401
    con = db()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute("""SELECT Id, EmployeeName, Email, MobileNumber, Department,
            Designation, JoiningDate, Address, Gender, Salary, IsDeleted
            FROM Employees WHERE IsDeleted=FALSE ORDER BY Id DESC""")
        rows = [as_json(r) for r in cur.fetchall()]
        return jsonify(success=True, count=len(rows), data=rows), 200
    except mysql.connector.Error as e:
        return jsonify(success=False, message="Database error.", detail=str(e)), 500
    finally:
        cur.close()
        con.close()

@api.route("/Employee/GetEmployeeById/<int:employee_id>", methods=["GET"])
def get_employee_by_id(employee_id):
    if not authenticated():
        return jsonify(success=False, message="Authentication required."), 401
    con = db()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute("""SELECT Id, EmployeeName, Email, MobileNumber, Department,
            Designation, JoiningDate, Address, Gender, Salary, IsDeleted
            FROM Employees WHERE Id=%s AND IsDeleted=FALSE""", (employee_id,))
        row = cur.fetchone()
        if not row:
            return jsonify(success=False, message="Employee not found."), 404
        return jsonify(success=True, data=as_json(row)), 200
    except mysql.connector.Error as e:
        return jsonify(success=False, message="Database error.", detail=str(e)), 500
    finally:
        cur.close()
        con.close()

@api.route("/Employee/AddEmployee", methods=["POST"])
def add_employee_api():
    if not authenticated():
        return jsonify(success=False, message="Authentication required."), 401
    from app import validate_employee_form
    data = request.get_json(silent=True) or {}
    values, error = validate_employee_form(data)
    if error:
        return jsonify(success=False, message=error), 400
    con = db()
    cur = con.cursor(dictionary=True)
    try:
        name, email, mobile, department, designation, joining_date, address, gender, salary = values
        cur.execute("""SELECT Email, MobileNumber FROM Employees WHERE IsDeleted=FALSE
            AND (LOWER(Email)=LOWER(%s) OR MobileNumber=%s)""", (email, mobile))
        duplicate = cur.fetchone()
        if duplicate:
            msg = "This email address is already registered!" if duplicate["Email"].lower() == email.lower() else "This mobile number is already registered!"
            return jsonify(success=False, message=msg), 409
        cur.execute("""INSERT INTO Employees
            (EmployeeName, Email, MobileNumber, Department, Designation, JoiningDate, Address, Gender, Salary)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""", values)
        con.commit()
        return jsonify(success=True, message="Employee added successfully.", employee_id=cur.lastrowid), 201
    except mysql.connector.Error as e:
        con.rollback()
        return jsonify(success=False, message="Database error.", detail=str(e)), 500
    finally:
        cur.close()
        con.close()

@api.route("/Employee/UpdateEmployee/<int:employee_id>", methods=["PUT"])
def update_employee_api(employee_id):
    if not authenticated():
        return jsonify(success=False, message="Authentication required."), 401
    from app import validate_employee_form
    data = request.get_json(silent=True) or {}
    values, error = validate_employee_form(data)
    if error:
        return jsonify(success=False, message=error), 400
    con = db()
    cur = con.cursor(dictionary=True)
    try:
        cur.execute("SELECT Id FROM Employees WHERE Id=%s AND IsDeleted=FALSE", (employee_id,))
        if not cur.fetchone():
            return jsonify(success=False, message="Employee not found."), 404
        name, email, mobile, department, designation, joining_date, address, gender, salary = values
        cur.execute("""SELECT Email, MobileNumber FROM Employees
            WHERE IsDeleted=FALSE AND Id!=%s
            AND (LOWER(Email)=LOWER(%s) OR MobileNumber=%s)""", (employee_id, email, mobile))
        duplicate = cur.fetchone()
        if duplicate:
            msg = "This email address is already registered!" if duplicate["Email"].lower() == email.lower() else "This mobile number is already registered!"
            return jsonify(success=False, message=msg), 409
        cur.execute("""UPDATE Employees SET EmployeeName=%s, Email=%s, MobileNumber=%s,
            Department=%s, Designation=%s, JoiningDate=%s, Address=%s, Gender=%s, Salary=%s
            WHERE Id=%s AND IsDeleted=FALSE""", values + (employee_id,))
        con.commit()
        return jsonify(success=True, message="Employee updated successfully."), 200
    except mysql.connector.Error as e:
        con.rollback()
        return jsonify(success=False, message="Database error.", detail=str(e)), 500
    finally:
        cur.close()
        con.close()

@api.route("/Employee/DeleteEmployee/<int:employee_id>", methods=["DELETE"])
def delete_employee_api(employee_id):
    if not authenticated():
        return jsonify(success=False, message="Authentication required."), 401
    con = db()
    cur = con.cursor()
    try:
        cur.execute("UPDATE Employees SET IsDeleted=TRUE WHERE Id=%s AND IsDeleted=FALSE", (employee_id,))
        con.commit()
        if cur.rowcount == 0:
            return jsonify(success=False, message="Employee not found or already deleted."), 404
        return jsonify(success=True, message="Employee soft-deleted successfully."), 200
    except mysql.connector.Error as e:
        con.rollback()
        return jsonify(success=False, message="Database error.", detail=str(e)), 500
    finally:
        cur.close()
        con.close()
