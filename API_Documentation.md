# Employee Management System – API Documentation

## 1. Project Overview

**Project Name:** Employee Management System  
**Backend:** Python Flask  
**Database:** MySQL  
**Frontend:** HTML, CSS, JavaScript  
**Authentication:** Session-based Authentication  
**API Format:** REST API (JSON)

## 2. Application Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Redirects to Login |
| GET, POST | `/login` | User Login |
| GET | `/dashboard` | Displays Dashboard |
| GET, POST | `/add_employee` | Add New Employee |
| GET | `/employees` | Display Employee List |
| GET | `/view_employee/<id>` | View Employee Details |
| GET, POST | `/edit_employee/<id>` | Update Employee |
| POST | `/delete_employee/<id>` | Soft Delete Employee |
| GET | `/deleted_employees` | Display Deleted Employees |
| POST | `/restore_employee/<id>` | Restore Deleted Employee |
| GET | `/logout` | Logout User |

## 3. REST API Endpoints

Base URL: `http://127.0.0.1:5000/api`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/Login` | Authenticate User |
| GET | `/Employee/GetAllEmployees` | Retrieve All Active Employees |
| GET | `/Employee/GetEmployeeById/<id>` | Retrieve Employee by ID |
| POST | `/Employee/AddEmployee` | Add New Employee |
| PUT | `/Employee/UpdateEmployee/<id>` | Update Existing Employee |
| DELETE | `/Employee/DeleteEmployee/<id>` | Soft Delete Employee |

## 4. API Authentication

- Users authenticate using their registered email and password through the Login API.
- Passwords are stored as secure password hashes.
- Successful login creates a server-side session.
- Protected APIs require an authenticated session.
- Postman requests must maintain the session cookie after login.
- Logout clears the user session.

## 5. API Request Details

### 5.1 Login

**Method:** POST  
**Endpoint:** `/api/Login`

Request Body:
```json
{
  "email": "admin@example.com",
  "password": "your_password"
}
```

### 5.2 Get All Employees

**Method:** GET  
**Endpoint:** `/api/Employee/GetAllEmployees`

Returns all employees that are not soft-deleted.

### 5.3 Get Employee By ID

**Method:** GET  
**Endpoint:** `/api/Employee/GetEmployeeById/1`

Returns employee details for the specified active employee ID.

### 5.4 Add Employee

**Method:** POST  
**Endpoint:** `/api/Employee/AddEmployee`

Request Body:
```json
{
  "EmployeeName": "Rahul Sharma",
  "Email": "rahul@example.com",
  "MobileNumber": "9876543210",
  "Department": "IT",
  "Designation": "Developer",
  "JoiningDate": "2026-12-01",
  "Address": "Gurugram",
  "Gender": "Male",
  "Salary": 35000
}
```

### 5.5 Update Employee

**Method:** PUT  
**Endpoint:** `/api/Employee/UpdateEmployee/1`

Accepts employee details in JSON format and updates the existing active employee record.

### 5.6 Delete Employee

**Method:** DELETE  
**Endpoint:** `/api/Employee/DeleteEmployee/1`

Performs a soft delete by setting `IsDeleted = TRUE`. The record is retained in the database.

## 6. HTTP Response Codes

| Status Code | Description |
|---|---|
| 200 | Request successful |
| 201 | Employee created successfully |
| 400 | Invalid or missing input |
| 401 | Authentication required or invalid credentials |
| 404 | Employee not found |
| 409 | Duplicate email or mobile number |
| 500 | Database or server error |

## 7. Database Details

**Database Name:** `employee_management`

**Tables:**

### Users
- Id
- Username
- Email
- PasswordHash
- IsActive
- CreatedDate
- Role

### Employees
- Id
- EmployeeName
- Email
- MobileNumber
- Department
- Designation
- JoiningDate
- Address
- Gender
- Salary
- IsActive
- IsDeleted
- CreatedDate
- ModifiedDate

## 8. Validation and Error Handling

- Employee name validation
- Email format validation
- Mobile number validation
- Required field validation
- Salary validation
- Duplicate email and mobile number checking
- Database error handling
- Authentication checks on protected APIs

## 9. Soft Delete

Employee records are not physically deleted from the database.

The `IsDeleted` field is updated to `TRUE` when an employee is deleted. Deleted records are excluded from the normal employee list and Get Employee By ID API.

The web application also provides functionality to view and restore deleted employee records.

## 10. API Testing

APIs are tested using Postman.

Testing includes:
- Login authentication
- Retrieve all employees
- Retrieve employee by ID
- Add employee
- Update employee
- Soft delete employee
- Validation and error responses

## 11. Application Execution

**Local Development URL:**  
`http://127.0.0.1:5000/`

**API Base URL:**  
`http://127.0.0.1:5000/api`

Run the application using:

```bash
python app.py
```
