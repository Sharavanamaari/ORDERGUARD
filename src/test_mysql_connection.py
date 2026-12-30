
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

connection = None

try:
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    if connection.is_connected():
        print("=" * 55)
        print("ORDERGUARD | MYSQL CONNECTION TEST")
        print("=" * 55)

        cursor = connection.cursor()

        cursor.execute("SELECT VERSION(), DATABASE()")

        result = cursor.fetchone()

        print("MySQL Version:", result[0])
        print("Connected Database:", result[1])
        print("Connection Status: SUCCESS")

        cursor.close()

except mysql.connector.Error as error:
    print("MySQL Connection Failed:", error)

finally:
    if connection and connection.is_connected():
        connection.close()
        print("Connection Closed.")
