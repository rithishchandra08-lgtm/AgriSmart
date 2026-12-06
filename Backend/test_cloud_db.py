import os
import certifi
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

try:
    connection = mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        ssl_ca=certifi.where(),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    print("TiDB Cloud connected successfully!")

    cursor = connection.cursor()
    cursor.execute("SHOW TABLES")

    for table in cursor.fetchall():
        print(table)

    cursor.close()
    connection.close()

except Exception as e:
    print("Connection failed:", e)