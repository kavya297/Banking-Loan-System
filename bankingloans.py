#======================================================================
# Banking Loan system
#======================================================================
# Features:
# 1.Apply for Loan --> check salary, calculate loan, EMI, and tenure
# 2.pay EMI --> pay monthly EMI and update balance
# 3.clear loan --> clear loan fully or partially
# 4.view history --> see all past payments, balance, and status
# 5.Data saved --> loans stored in loans.json file
#======================================================================

from datetime import datetime
from db_connection import insert_loan, get_connection

MIN_SALARY = 20000




def safe_date_input(msg):
    while True:
        date_str = input(msg)
        try:
            datetime.strptime(date_str, "%d-%m-%Y")
            return date_str
        except ValueError:
            print("Invalid date format.\n")

def next_due(start_date):
    d = datetime.strptime(start_date, "%d-%m-%Y")

    if d.month == 12:
        nxt = d.replace(year=d.year +1, month=1)
    else:
        nxt = d.replace(month=d.month+1)
    return nxt.strftime("%d-%m-%Y")

def genegrate_id(data):
    if not data:
        return 1001
    
    max_id = max(loan['loan_id'] for loan in data)
    return max_id + 1




def apply_loan():

    name = input("Enter your name: ")

    try:
        salary = int(input("Enter your monthly salary: "))
    except ValueError:
        print("Invalid salary amount.")
        return

    if salary <= MIN_SALARY:
        print("Salary is not eligible.")
        return

    loan_amt = salary * 10
    emi = int(salary * 0.10)
    months = loan_amt // emi

    print(f"Loan Amount: {loan_amt}")
    print(f"EMI: {emi}")
    print(f"Tenure: {months}")

    confirm = input("Do you want to proceed? (Yes/No): ").lower()

    if confirm != "yes":
        print("Loan Cancelled!")
        return

    start_date = safe_date_input(
        "Enter loan start date (dd-mm-yyyy): "
    )

    first_due = next_due(start_date)

    # First create the dictionary
    record = {
        "name": name,
        "salary": salary,
        "loan_amount": loan_amt,
        "emi": emi,
        "tenure": months,
        "balance": loan_amt,
        "status": "Ongoing",
        "next_due": first_due
    }

    # Then insert into MySQL
    loan_id = insert_loan(record)

    if loan_id is not None:
        print(f"Loan Approved! Your Loan ID: {loan_id}")
    else:
        print("Loan application failed.")

def pay_emi():
    try:
        loan_id = int(input("Enter your Loan ID: "))
    except ValueError:
        print("Invalid Loan ID.\n")
        return

    con = get_connection()

    if con is None:
        return

    cursor = None

    try:
        cursor = con.cursor(dictionary=True)

        # Step 1: Fetch loan details
        query = "SELECT * FROM loans WHERE loan_id = %s"
        cursor.execute(query, (loan_id,))

        loan = cursor.fetchone()

        if not loan:
            print("Loan not found!\n")
            return

        if loan["status"] == "Cleared":
            print("Loan already cleared!\n")
            return

        print(f"Next EMI Due: {loan['next_due']}")

        # Step 2: Accept EMI amount
        try:
            amt = int(input(f"Enter EMI ({loan['emi']}): "))
        except ValueError:
            print("Invalid amount.\n")
            return

        if amt != loan["emi"]:
            print(f"Wrong EMI Amount. Expected: {loan['emi']}, Got: {amt}")
            return

        # Step 3: Calculate updated loan details
        balance = loan["balance"] - amt
        tenure = loan["tenure"] - 1

        if balance <= 0:
            balance = 0
            tenure = 0
            status = "Cleared"
            new_due = loan["next_due"]
        else:
            status = "Ongoing"

            current_due = loan["next_due"].strftime("%d-%m-%Y")
            new_due = next_due(current_due)

        # Step 4: Update loans table
        update_query = """
        UPDATE loans
        SET balance = %s,
            tenure = %s,
            status = %s,
            next_due = %s
        WHERE loan_id = %s
        """

        if balance == 0:
            next_due_date = loan["next_due"]
        else:
            next_due_date = datetime.strptime(
                new_due, "%d-%m-%Y"
            ).date()

        cursor.execute(
            update_query,
            (balance, tenure, status, next_due_date, loan_id)
        )

        # Step 5: Insert payment history
        payment_query = """
        INSERT INTO payments (loan_id, payment_date, amount)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            payment_query,
            (loan_id, loan["next_due"], amt)
        )

        con.commit()

        if status == "Cleared":
            print("Loan Cleared!")
        else:
            print(f"EMI Paid Successfully!")
            print(f"Balance Left: {balance}")
            print(f"Remaining Tenure: {tenure} months.")

    except Exception as e:
        con.rollback()
        print("Payment Error:", e)

    finally:
        if cursor is not None:
            cursor.close()

        con.close()

def clear_loan():
    try:
        loan_id = int(input("Enter your Loan ID: "))
    except ValueError:
        print("Invalid Loan ID.\n")
        return

    con = get_connection()

    if con is None:
        return

    cursor = None

    try:
        cursor = con.cursor(dictionary=True)

        # Step 1: Fetch loan details
        query = "SELECT * FROM loans WHERE loan_id = %s"
        cursor.execute(query, (loan_id,))

        loan = cursor.fetchone()

        if not loan:
            print("Loan not found!\n")
            return

        if loan['status'] == "Cleared":
            print("Loan already cleared!\n")
            return

        print(f"Balance Left: {loan['balance']}")

        # Step 2: Accept clearance amount
        try:
            amt = int(input("Enter amount to clear (full/partial): "))
        except ValueError:
            print("Invalid Amount.")
            return

        if amt <= 0:
            print("Amount must be greater than zero.")
            return

        # Step 3: Validate amount
        if amt == loan['balance']:
            balance = 0
            tenure = 0
            status = "Cleared"

        elif amt < loan['balance'] and amt % loan['emi'] == 0:
            months_reduced = amt // loan['emi']

            balance = loan['balance'] - amt
            tenure = loan['tenure'] - months_reduced
            status = "Ongoing"

        else:
            print("Invalid amount. Must match full balance or be a multiple of EMI.")
            return

        # Step 4: Accept payment date
        pay_date = safe_date_input(
            "Enter payment date (dd-mm-yyyy): "
        )

        payment_date = datetime.strptime(
            pay_date, "%d-%m-%Y"
        ).date()

        # Step 5: Update loans table
        update_query = """
        UPDATE loans
        SET balance = %s,
            tenure = %s,
            status = %s
        WHERE loan_id = %s
        """

        cursor.execute(
            update_query,
            (balance, tenure, status, loan_id)
        )

        # Step 6: Insert payment record
        payment_query = """
        INSERT INTO payments (loan_id, payment_date, amount)
        VALUES (%s, %s, %s)
        """

        cursor.execute(
            payment_query,
            (loan_id, payment_date, amt)
        )

        con.commit()

        # Step 7: Display result
        if status == "Cleared":
            print("Loan Cleared Successfully!\n")
        else:
            print(f"Partial Clearance Done. Paid: {amt}")
            print(f"Remaining Balance: {balance}")
            print(f"New Tenure: {tenure} months.")

    except Exception as e:
        con.rollback()
        print("Clear Loan Error:", e)

    finally:
        if cursor is not None:
            cursor.close()

        con.close()


def view_history():
    try:
        loan_id = int(input("Enter your loan ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    con = get_connection()

    if con is None:
        return

    cursor = None

    try:
        cursor = con.cursor(dictionary=True)

        # Step 1: Fetch loan details
        query = "SELECT * FROM loans WHERE loan_id = %s"
        cursor.execute(query, (loan_id,))

        loan = cursor.fetchone()

        if not loan:
            print("Loan not found!\n")
            return

        print(f"\nPayment History for Loan ID {loan['loan_id']} - {loan['name']}")

        # Step 2: Fetch payment history
        history_query = """
        SELECT payment_date, amount
        FROM payments
        WHERE loan_id = %s
        ORDER BY payment_id
        """

        cursor.execute(history_query, (loan_id,))
        payments = cursor.fetchall()

        if not payments:
            print("No payments made yet.")

        for payment in payments:
            print(
                f"Date: {payment['payment_date']} "
                f"- Amount: {payment['amount']}"
            )

        # Step 3: Display loan summary
        print(f"\nBalance Remaining: {loan['balance']}")
        print(f"Status: {loan['status']}")

        if loan['status'] == 'Ongoing':
            print(f"Next EMI Due: {loan['next_due']}")
            print(f"Remaining Tenure: {loan['tenure']} months")

    except Exception as e:
        print("History Error:", e)

    finally:
        if cursor is not None:
            cursor.close()

        con.close()



def main():
    while True:
        print("\n======= Banking Loan System =======")
        print("1. Apply for Loan")
        print("2. Pay EMI")
        print("3. Clear Loan")
        print("4. View History")
        print("5. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            apply_loan()
        elif choice == "2":
            pay_emi()
        elif choice == "3":
            clear_loan()
        elif choice == "4":
            view_history()
        elif choice == "5":
            print("Thank you for using the Banking Loan System!")
            break
        else:
            print("Invalid choice. Please try again.")


main()