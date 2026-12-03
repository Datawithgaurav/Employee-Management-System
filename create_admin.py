
import mysql.connector
from werkzeug.security import generate_password_hash
from config import Config

connection = None
cursor = None

try:
    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME
    )

    cursor = connection.cursor()

    print("\n===== CREATE USER ACCOUNT =====")

    username = input("Enter Username: ").strip()
    email = input("Enter Email: ").strip()
    password = input("Enter Password: ")

    print("\nSelect Role:")
    print("1. Admin")
    print("2. HR")

    role_choice = input("Enter Choice (1/2): ").strip()

    if role_choice == "1":
        role = "Admin"
    elif role_choice == "2":
        role = "HR"
    else:
        raise ValueError("Invalid role selection!")

    if not username or not email or not password:
        raise ValueError("All fields are required!")

    hashed_password = generate_password_hash(password)

    query = """
        INSERT INTO Users
        (Username, Email, PasswordHash, Role)
        VALUES (%s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (username, email, hashed_password, role)
    )

    connection.commit()

    print("\nUser Account Created Successfully!")
    print("Username:", username)
    print("Email:", email)
    print("Role:", role)

except (mysql.connector.Error, ValueError) as error:
    if connection and connection.is_connected():
        connection.rollback()

    print("Error:", error)

finally:
    if cursor:
        cursor.close()

    if connection and connection.is_connected():
        connection.close()
