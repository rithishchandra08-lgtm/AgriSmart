
import mysql.connector
import os

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="crop_app",
        password=os.getenv("DB_PASSWORD"),
        database="crop_prediction"
    )

    if connection.is_connected():
        print("MySQL connected successfully!")

except mysql.connector.Error as error:
    print("Error connecting to MySQL:", error)

finally:
    if 'connection' in locals() and connection.is_connected():
        connection.close()
