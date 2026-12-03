
# Employee Management System
## Login Authentication and Employee Management using CRUD Operations

## 1. Project Overview
The Employee Management System is a web-based application developed using Python Flask and MySQL. It provides secure user authentication and employee record management through CRUD operations.

## 2. Technology Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- Database: MySQL
- Database Tool: MySQL Workbench
- API Testing: Postman
- Code Editor: Visual Studio Code

## 3. Main Features

### Authentication
- User Login Authentication
- Password Hashing
- Session Management
- Admin and HR User Roles
- Logout Functionality

### Employee Management
- View Employee List
- Add New Employee
- View Employee Details by ID
- Update Employee Information
- Soft Delete Employees
- Restore Deleted Employees
- Search and Filter Employees
- Form Validation
- Duplicate Email and Mobile Validation

### Additional Features
- Export Employee Records to CSV
- Print Employee List

## 4. Database Structure

Database Name: employee_management

Tables:

### Users
- Id
- Username
- Email
- PasswordHash
- Role
- IsActive
- CreatedDate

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

## 5. REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/Login | User Login |
| GET | /api/Employee/GetAllEmployees | Get All Employees |
| GET | /api/Employee/GetEmployeeById/{id} | Get Employee by ID |
| POST | /api/Employee/AddEmployee | Add Employee |
| PUT | /api/Employee/UpdateEmployee/{id} | Update Employee |
| DELETE | /api/Employee/DeleteEmployee/{id} | Soft Delete Employee |

## 6. Project Setup

1. Install Python and MySQL Server.
2. Open the project folder in Visual Studio Code.
3. Create and activate a Python virtual environment.
4. Install dependencies:

   pip install -r requirements.txt

5. Create the database by executing employee_management.sql in MySQL Workbench.
6. Configure database credentials in config.py or the project's environment configuration.
7. Run the Flask application:

   python app.py

8. Open the application:

   http://127.0.0.1:5000/

## 7. API Testing

- Import Employee_Management_API.postman_collection.json into Postman.
- Configure the local application URL.
- Log in using valid user credentials.
- Test all six REST API endpoints.
- Verify successful responses and error handling.

## 8. Project Files

- app.py – Main Flask application
- api_routes.py – REST API endpoints
- config.py – Database configuration
- create_admin.py – User account creation
- templates/ – HTML templates
- static/ – CSS and JavaScript files
- employee_management.sql – Database creation script
- API_Documentation.md – API documentation
- requirements.txt – Python dependencies
- Employee_Management_API.postman_collection.json – Postman API collection

## 9. Conclusion

The Employee Management System implements login authentication and employee CRUD operations using Python Flask and MySQL. It also provides REST APIs, soft delete functionality, form validation and Postman-based API testing.
