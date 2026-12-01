# Banking Loan Management System

## Project Overview
The Banking Loan Management System is a Python and MySQL-based application that helps users manage loan applications, EMI payments, loan clearance and payment history.

## Technologies Used
- Python
- MySQL
- MySQL Connector
- SQL

## Features

1. **Apply for Loan**
   - Check salary eligibility.
   - Calculate loan amount.
   - Calculate EMI and loan tenure.

2. **Pay EMI**
   - Make monthly EMI payments.
   - Update remaining loan balance.
   - Update loan status.

3. **Clear Loan**
   - Full loan clearance.
   - Partial loan clearance.

4. **View Payment History**
   - View previous payments.
   - Check remaining balance.
   - View loan status and next EMI due date.

## Project Structure

```text
Banking Loan System/
│
├── bankingloans.py
├── db_connection.py
├── test_connection.py
├── .gitignore
├── .env
└── README.md
```

## Installation

1. Install Python.
2. Install MySQL.
3. Install required Python packages:

```bash
pip install mysql-connector-python python-dotenv
```

4. Create the MySQL database named `banking_loan_system`.
5. Create the required `loans` and `payments` tables.
6. Configure database credentials in the `.env` file.

Example `.env` configuration:

```env
DB_PASSWORD=your_mysql_password
```

## Run the Project

```bash
python bankingloans.py
```

## Author
Developed as a Python and MySQL project.
