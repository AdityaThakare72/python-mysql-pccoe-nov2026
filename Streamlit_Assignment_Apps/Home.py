"""Home page. Run with:  streamlit run Home.py"""
import mysql.connector
import streamlit as st

from db import DB_CONFIG, get_connection, reset_database

st.set_page_config(page_title="Python Assignment Apps", layout="wide")

st.title("Python Assignment Apps")
st.write(
    "Each page in the sidebar turns one assignment into a small web app. "
    "Same Python logic as the notebooks: file handling, exceptions and MySQL. "
    "Streamlit only adds the buttons, tables and charts."
)

st.subheader("Pages")
st.markdown(
    """
| Page | Assignment | Uses |
|---|---|---|
| Student Performance | A5-I | CSV file, pandas, functions |
| Log Analyzer | A5-III | Text file, string parsing, Counter |
| Library | A5-II | JSON file, classes, custom exceptions |
| Payroll | A6-I | MySQL: insert, select, update |
| Banking | A6-II | MySQL transactions: commit and rollback |
"""
)

st.subheader("Database check")
st.write(f"Connecting as **{DB_CONFIG['user']}** to **{DB_CONFIG['database']}** on {DB_CONFIG['host']}.")

col1, col2 = st.columns(2)

with col1:
    if st.button("Test connection"):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT VERSION()")
            st.success(f"Connected. MySQL version {cur.fetchone()[0]}")
            cur.close()
            conn.close()
        except mysql.connector.Error as e:
            st.error(f"Could not connect: {e}")

with col2:
    if st.button("Create / reset practice tables"):
        try:
            n = reset_database()
            st.success(f"Done: ran {n} SQL statements. Employees and accounts are back to the sample data.")
        except mysql.connector.Error as e:
            st.error(f"Setup failed: {e}")

st.caption("The Payroll and Banking pages need the practice tables. Click the reset button once before using them.")
