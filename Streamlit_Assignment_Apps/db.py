"""Database helpers shared by the Payroll and Banking pages."""
from pathlib import Path

import mysql.connector

# Change these to match your MySQL setup
DB_CONFIG = {
    "host": "localhost",
    "user": "student",
    "password": "student123",
    "database": "python_demo",
}

SETUP_SQL = Path(__file__).parent / "data" / "python_mysql_setup.sql"


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def reset_database():
    """Run python_mysql_setup.sql: recreates all practice tables with sample data."""
    with open(SETUP_SQL) as f:
        lines = [line for line in f if not line.strip().startswith("--")]
    statements = [s.strip() for s in "".join(lines).split(";") if s.strip()]

    config = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    conn = mysql.connector.connect(**config)
    cur = conn.cursor()
    try:
        for stmt in statements:
            cur.execute(stmt)
        conn.commit()
    finally:
        cur.close()
        conn.close()
    return len(statements)
