from db_connection import get_connection

con = get_connection()

if con:
    print("Python connected to MySQL!")
    con.close()