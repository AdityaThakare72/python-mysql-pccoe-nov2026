"""A6-II: Banking with transactions (commit / rollback)."""
import sys
from pathlib import Path

import mysql.connector
import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).parent.parent))      # so we can import db.py
from db import get_connection


class InsufficientFundsError(Exception):
    pass


def get_balance(cur, acc_no):
    cur.execute("SELECT balance FROM accounts WHERE acc_no = %s", (acc_no,))
    row = cur.fetchone()
    if row is None:
        raise ValueError(f"Account {acc_no} not found")
    return float(row[0])


def run_transaction(steps):
    """Run steps(cur) inside one transaction: commit if it works, rollback if anything fails."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        steps(cur)
        conn.commit()
    except (ValueError, InsufficientFundsError, mysql.connector.Error):
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def deposit(acc_no, amount):
    def steps(cur):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        get_balance(cur, acc_no)
        cur.execute("UPDATE accounts SET balance = balance + %s WHERE acc_no = %s", (amount, acc_no))
    run_transaction(steps)


def withdraw(acc_no, amount):
    def steps(cur):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if get_balance(cur, acc_no) < amount:
            raise InsufficientFundsError(f"Account {acc_no} does not have {amount:,.2f}")
        cur.execute("UPDATE accounts SET balance = balance - %s WHERE acc_no = %s", (amount, acc_no))
    run_transaction(steps)


def transfer(from_acc, to_acc, amount):
    def steps(cur):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if from_acc == to_acc:
            raise ValueError("Choose two different accounts")
        if get_balance(cur, from_acc) < amount:
            raise InsufficientFundsError(f"Account {from_acc} does not have {amount:,.2f}")
        cur.execute("UPDATE accounts SET balance = balance - %s WHERE acc_no = %s", (amount, from_acc))
        cur.execute("UPDATE accounts SET balance = balance + %s WHERE acc_no = %s", (amount, to_acc))
        if cur.rowcount == 0:
            raise ValueError(f"Account {to_acc} not found")
    run_transaction(steps)


def load_accounts():
    with get_connection() as conn:
        return pd.read_sql("SELECT acc_no, holder, balance FROM accounts", conn)


st.title("Banking")

try:
    accounts = load_accounts()
except Exception as e:
    st.error(f"Could not load accounts: {e}. Use 'Create / reset practice tables' on the Home page.")
    st.stop()

acc_list = accounts["acc_no"].tolist()

dep_tab, wd_tab, tr_tab = st.tabs(["Deposit", "Withdraw", "Transfer"])

with dep_tab:
    with st.form("deposit"):
        acc = st.selectbox("Account", acc_list)
        amount = st.number_input("Amount", min_value=0.0, step=500.0)
        if st.form_submit_button("Deposit"):
            try:
                deposit(acc, amount)
                st.success(f"Deposited {amount:,.2f} into {acc}")
            except (ValueError, mysql.connector.Error) as e:
                st.error(f"Deposit failed: {e}")

with wd_tab:
    with st.form("withdraw"):
        acc = st.selectbox("Account", acc_list, key="wd_acc")
        amount = st.number_input("Amount", min_value=0.0, step=500.0, key="wd_amt")
        if st.form_submit_button("Withdraw"):
            try:
                withdraw(acc, amount)
                st.success(f"Withdrew {amount:,.2f} from {acc}")
            except (ValueError, InsufficientFundsError, mysql.connector.Error) as e:
                st.error(f"Withdrawal failed: {e}")

with tr_tab:
    with st.form("transfer"):
        c1, c2 = st.columns(2)
        from_acc = c1.selectbox("From", acc_list)
        to_acc = c2.number_input("To account no", min_value=1, step=1, value=1002,
                                 help="Type a number that doesn't exist (e.g. 9999) to see the rollback")
        amount = st.number_input("Amount", min_value=0.0, step=500.0, key="tr_amt")
        if st.form_submit_button("Transfer"):
            try:
                transfer(from_acc, int(to_acc), amount)
                st.success(f"Transferred {amount:,.2f} from {from_acc} to {to_acc}")
            except (ValueError, InsufficientFundsError, mysql.connector.Error) as e:
                st.error(f"Transfer cancelled and rolled back: {e}")

st.subheader("Accounts")
accounts = load_accounts()
st.dataframe(accounts, hide_index=True)
st.metric("Total money in the bank", f"{accounts['balance'].astype(float).sum():,.2f}")
st.caption("After a failed transfer the total stays the same: rollback undid the half-done debit.")
