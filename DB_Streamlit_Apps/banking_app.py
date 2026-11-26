"""Banking Transactions as a web app.

Run with:  streamlit run banking_app.py
Needs the accounts table in MySQL (python_mysql_setup.sql).
"""
import mysql.connector
import streamlit as st

# Same MySQL login as the MySQL session
DB_CONFIG = {
    "host": "localhost",
    "user": "student",
    "password": "student123",
    "database": "python_demo",
}


class InsufficientFundsError(Exception):
    pass


# ---------- same functions as the notebook ----------
# One change: instead of print(), a failed operation rolls back and then
# raises the error again, so the web page can show it.

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_balance(cur, acc_no):
    cur.execute("SELECT balance FROM accounts WHERE acc_no = %s", (acc_no,))
    row = cur.fetchone()
    if row is None:
        raise ValueError(f"Account {acc_no} not found")
    return row[0]


def deposit(acc_no, amount):
    conn = get_connection()
    cur = conn.cursor()
    try:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        get_balance(cur, acc_no)
        cur.execute("UPDATE accounts SET balance = balance + %s WHERE acc_no = %s", (amount, acc_no))
        conn.commit()
    except (ValueError, mysql.connector.Error):
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def withdraw(acc_no, amount):
    conn = get_connection()
    cur = conn.cursor()
    try:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if get_balance(cur, acc_no) < amount:
            raise InsufficientFundsError(f"Account {acc_no} does not have {amount}")
        cur.execute("UPDATE accounts SET balance = balance - %s WHERE acc_no = %s", (amount, acc_no))
        conn.commit()
    except (ValueError, InsufficientFundsError, mysql.connector.Error):
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def transfer(from_acc, to_acc, amount):
    conn = get_connection()
    cur = conn.cursor()
    try:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if get_balance(cur, from_acc) < amount:
            raise InsufficientFundsError(f"Account {from_acc} does not have {amount}")
        cur.execute("UPDATE accounts SET balance = balance - %s WHERE acc_no = %s", (amount, from_acc))
        cur.execute("UPDATE accounts SET balance = balance + %s WHERE acc_no = %s", (amount, to_acc))
        if cur.rowcount == 0:
            raise ValueError(f"Account {to_acc} not found")
        conn.commit()                       # both updates saved together
    except (ValueError, InsufficientFundsError, mysql.connector.Error):
        conn.rollback()                     # undo the half-done debit
        raise
    finally:
        cur.close()
        conn.close()


def get_accounts():
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("SELECT acc_no, holder, balance FROM accounts")
            return cur.fetchall()


# ---------- show it on the web page ----------

st.title("Banking Transactions")

try:
    accounts = get_accounts()
except mysql.connector.Error as e:
    st.error(f"Could not connect to MySQL: {e}")
    st.stop()

acc_numbers = [a["acc_no"] for a in accounts]

col1, col2, col3 = st.columns(3)

with col1:                          # everything indented here goes in the first column
    st.subheader("Deposit")
    dep_acc = st.selectbox("Account", acc_numbers, key="dep_acc")
    dep_amount = st.number_input("Amount", min_value=0, step=500, key="dep_amount")
    if st.button("Deposit"):
        try:
            deposit(dep_acc, dep_amount)
            st.success(f"Deposited {dep_amount} into {dep_acc}")
        except (ValueError, mysql.connector.Error) as e:
            st.error(f"Deposit failed: {e}")

with col2:
    st.subheader("Withdraw")
    wd_acc = st.selectbox("Account", acc_numbers, key="wd_acc")
    wd_amount = st.number_input("Amount", min_value=0, step=500, key="wd_amount")
    if st.button("Withdraw"):
        try:
            withdraw(wd_acc, wd_amount)
            st.success(f"Withdrew {wd_amount} from {wd_acc}")
        except (ValueError, InsufficientFundsError, mysql.connector.Error) as e:
            st.error(f"Withdrawal failed: {e}")

with col3:
    st.subheader("Transfer")
    from_acc = st.selectbox("From account", acc_numbers)
    to_acc = st.number_input("To account", min_value=1, step=1, value=1002)
    tr_amount = st.number_input("Amount", min_value=0, step=500, key="tr_amount")
    st.caption("Type 9999 as the To account to see a rollback.")
    if st.button("Transfer"):
        try:
            transfer(from_acc, to_acc, tr_amount)
            st.success(f"Transferred {tr_amount} from {from_acc} to {to_acc}")
        except (ValueError, InsufficientFundsError, mysql.connector.Error) as e:
            st.error(f"Transfer cancelled and rolled back: {e}")

st.subheader("Accounts")
accounts = get_accounts()           # read again, so the table shows the latest balances
st.table(accounts)
st.metric("Total money in the bank", sum(a["balance"] for a in accounts))
