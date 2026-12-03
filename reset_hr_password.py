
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

    email = "hr@gmail.com"
    new_password = input("Enter New HR Password: ")

    hashed_password = generate_password_hash(new_password)

    query = """
        UPDATE Users
        SET PasswordHash = %s,
            IsActive = TRUE
        WHERE Email = %s
    """

    cursor.execute(query, (hashed_password, email))
    connection.commit()

    if cursor.rowcount > 0:
        print("HR Password Reset Successfully!")
    else:
        print("HR Account Not Found!")

except mysql.connector.Error as error:
    print("Database Error:", error)

finally:
    if cursor:
        cursor.close()

    if connection and connection.is_connected():
        connection.close()
