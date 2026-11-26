"""Payroll Management as a web app.

Run with:  streamlit run payroll_app.py
Needs the employees table in MySQL (python_mysql_setup.sql).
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


# ---------- same functions as the notebook ----------

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def calculate_salary(basic, allowances, deductions):
    return basic + allowances - deductions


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
            return cur.lastrowid


def update_basic_pay(emp_id, new_basic):
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("SELECT allowances, deductions FROM employees WHERE emp_id = %s", (emp_id,))
            emp = cur.fetchone()
            if emp is None:
                raise ValueError(f"No employee with id {emp_id}")
            net = calculate_salary(new_basic, emp["allowances"], emp["deductions"])
            cur.execute(
                "UPDATE employees SET basic_pay = %s, net_salary = %s WHERE emp_id = %s",
                (new_basic, net, emp_id),
            )
            conn.commit()
            return net


def get_employees():
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("SELECT emp_id, name, department, net_salary FROM employees")
            return cur.fetchall()


# ---------- show it on the web page ----------

st.title("Payroll Management")

left, right = st.columns(2)

with left:                          # everything indented here goes in the left column
    st.subheader("Add an employee")
    name = st.text_input("Name")
    department = st.selectbox("Department", ["IT", "HR", "Finance", "Sales"])
    basic = st.number_input("Basic pay", min_value=0, step=1000)
    allowances = st.number_input("Allowances", min_value=0, step=500)
    deductions = st.number_input("Deductions", min_value=0, step=500)

    if st.button("Add employee"):
        if name.strip() == "":
            st.error("Please enter a name")
        else:
            try:
                new_id = add_employee(name.strip(), department, basic, allowances, deductions)
                st.success(f"Added employee {new_id}")
            except mysql.connector.Error as e:
                st.error(f"Database error: {e}")

with right:
    st.subheader("Update basic pay")
    emp_id = st.number_input("Employee id", min_value=1, step=1)
    new_basic = st.number_input("New basic pay", min_value=0, step=1000)

    if st.button("Update"):
        try:
            net = update_basic_pay(emp_id, new_basic)
            st.success(f"Employee {emp_id}: new net salary {net}")
        except ValueError as e:
            st.error(str(e))
        except mysql.connector.Error as e:
            st.error(f"Database error: {e}")

st.subheader("All employees")
try:
    employees = get_employees()
except mysql.connector.Error as e:
    st.error(f"Could not connect to MySQL: {e}")
    st.stop()

st.table(employees)

avg = sum(e["net_salary"] for e in employees) / len(employees)
st.metric("Average net salary", f"{avg:.2f}")

st.write("**Earning above average**")
for e in employees:
    if e["net_salary"] > avg:
        st.write(f"- {e['name']} ({e['net_salary']})")
