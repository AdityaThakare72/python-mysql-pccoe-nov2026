"""A6-I: Payroll management on MySQL."""
import sys
from pathlib import Path

import mysql.connector
import pandas as pd
import streamlit as st

sys.path.append(str(Path(__file__).parent.parent))      # so we can import db.py
from db import get_connection


def calculate_salary(basic, allowances, deductions):
    return basic + allowances - deductions


def load_employees():
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM employees ORDER BY emp_id")
            return pd.DataFrame(cur.fetchall())


def add_employee(name, department, basic, allowances, deductions):
    net = calculate_salary(basic, allowances, deductions)
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO employees
                   (name, department, basic_pay, allowances, deductions, net_salary)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (name, department, basic, allowances, deductions, net),
            )
            conn.commit()
            return cur.lastrowid, net


def update_basic_pay(emp_id, new_basic):
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("SELECT allowances, deductions FROM employees WHERE emp_id = %s", (emp_id,))
            emp = cur.fetchone()
            if emp is None:
                raise ValueError(f"No employee with id {emp_id}")
            net = calculate_salary(new_basic, float(emp["allowances"]), float(emp["deductions"]))
            cur.execute(
                "UPDATE employees SET basic_pay = %s, net_salary = %s WHERE emp_id = %s",
                (new_basic, net, emp_id),
            )
            conn.commit()
            return net


st.title("Payroll")

add_tab, update_tab = st.tabs(["Add employee", "Update basic pay"])

with add_tab:
    with st.form("add", clear_on_submit=True):
        name = st.text_input("Name")
        department = st.selectbox("Department", ["IT", "HR", "Finance", "Sales"])
        c1, c2, c3 = st.columns(3)
        basic = c1.number_input("Basic pay", min_value=0.0, step=1000.0)
        allowances = c2.number_input("Allowances", min_value=0.0, step=500.0)
        deductions = c3.number_input("Deductions", min_value=0.0, step=500.0)
        if st.form_submit_button("Add employee"):
            if not name.strip():
                st.error("Name is required")
            else:
                try:
                    emp_id, net = add_employee(name.strip(), department, basic, allowances, deductions)
                    st.success(f"Added employee {emp_id}. Net salary: {net:,.2f}")
                except mysql.connector.Error as e:
                    st.error(f"Database error: {e}")

with update_tab:
    with st.form("update"):
        emp_id = st.number_input("Employee id", min_value=1, step=1)
        new_basic = st.number_input("New basic pay", min_value=0.0, step=1000.0)
        if st.form_submit_button("Update"):
            try:
                net = update_basic_pay(int(emp_id), new_basic)
                st.success(f"Employee {emp_id}: new net salary {net:,.2f}")
            except ValueError as e:
                st.error(str(e))
            except mysql.connector.Error as e:
                st.error(f"Database error: {e}")

st.subheader("Employees")
try:
    df = load_employees()
except mysql.connector.Error as e:
    st.error(f"Could not load employees: {e}. Use 'Create / reset practice tables' on the Home page.")
    st.stop()

if df.empty:
    st.info("No employees yet.")
else:
    st.dataframe(df, hide_index=True)
    avg = df["net_salary"].astype(float).mean()
    st.metric("Average net salary", f"{avg:,.2f}")
    st.write("**Earning above average**")
    st.dataframe(df[df["net_salary"].astype(float) > avg][["name", "department", "net_salary"]], hide_index=True)
