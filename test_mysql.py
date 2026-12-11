
import mysql.connector

connection = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password=input("Enter your MySQL password: "),
    database="f1_performance_intelligence"
)

if connection.is_connected():
    print("SUCCESS: Python connected to the F1 database!")

    cursor = connection.cursor()
    cursor.execute("SELECT DATABASE(), VERSION()")
    result = cursor.fetchone()

    print("Database:", result[0])
    print("MySQL version:", result[1])

    cursor.close()
    connection.close()
    print("Connection closed successfully.")
