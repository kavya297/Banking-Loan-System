
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    try:
        con = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv("DB_PASSWORD"),
            database="banking_loan_system"
        )

        print("MySQL Connected Successfully!")
        return con

    except mysql.connector.Error as e:
        print("Database Connection Error:", e)
        return None


def insert_loan(record):
    con = get_connection()

    if con is None:
        return None

    try:
        cursor = con.cursor()

        query = """
        INSERT INTO loans
        (name, salary, loan_amount, emi, tenure,
         balance, status, next_due)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            record['name'],
            record['salary'],
            record['loan_amount'],
            record['emi'],
            record['tenure'],
            record['balance'],
            record['status'],
            datetime.strptime(record['next_due'], "%d-%m-%Y").date()
        )

        cursor.execute(query, values)
        con.commit()

        loan_id = cursor.lastrowid
        print("Loan inserted successfully!")
        return loan_id

    except mysql.connector.Error as e:
        print("Insert Error:", e)
        con.rollback()
        return None

    finally:
        cursor.close()
        con.close()

