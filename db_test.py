
import mysql.connector
from config import Config

try:
    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME
    )

    if connection.is_connected():
        print("MySQL Connection Successful!")
        print("Database:", Config.DB_NAME)

    connection.close()

except mysql.connector.Error as error:
    print("Database Connection Failed!")
    print("Error:", error)
