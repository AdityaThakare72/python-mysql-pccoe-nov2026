# Python, File Handling, Exceptions, MySQL, and Streamlit

This repository contains Python learning sessions, sample data, MySQL exercises, and small Streamlit web applications. 

## Repository contents

| Path | Description |
| --- | --- |
| `S1_Python_File_Handling/` | Reading and writing text, CSV, JSON, and log files |
| `S2_Python_Exception_Handling/` | Python exceptions, error handling, and related file exercises |
| `S3_Python_MySQL/` | MySQL connection, queries, transactions, joins, and CSV/JSON exports |
| `Basic_st_demo/` | Student performance analyzer built with Streamlit |
| `DB_Streamlit_Apps/` | Banking and payroll web applications connected to MySQL |
| `demos_and_projects/` | Combined assignment demo notebook and supporting files |
| `data/` | Shared sample CSV, JSON, log, and SQL files |

The repository also includes setup PDFs for MySQL, Python, and Streamlit on Windows 11.

## Requirements

- Python 3
- Jupyter Notebook or JupyterLab
- MySQL 8 or MariaDB
- Python packages:
  - `mysql-connector-python`
  - `streamlit`

Install the Python packages with:

```bash
python -m pip install mysql-connector-python streamlit jupyter
```

## Getting started

Clone or download the repository, open a terminal in the repository root, and start Jupyter:

```bash
jupyter notebook
```

Then open the notebooks in `S1_Python_File_Handling`, `S2_Python_Exception_Handling`, or `S3_Python_MySQL`.

## MySQL setup

Make sure the MySQL or MariaDB server is running. From the repository root, initialize the shared database using one of the setup scripts:

```bash
mysql -u adi -p < DB_Streamlit_Apps/python_mysql_setup.sql
```

You can use the setup script from another session folder with the same database name:

```bash
mysql -u adi -p < S3_Python_MySQL/python_mysql_setup.sql
```

The script creates the `python_demo` database and the following tables:

- `employees`
- `accounts`
- `students`
- `courses`
- `enrollments`

It also inserts sample records. If `adi` is not an existing MySQL user, replace it with your own MySQL username.

## Running the Streamlit applications

Run each app from the repository root:

```bash
streamlit run Basic_st_demo/student_analyzer_app.py
streamlit run DB_Streamlit_Apps/payroll_app.py
streamlit run DB_Streamlit_Apps/banking_app.py
```

Streamlit opens the app in your default browser.

### Database login configuration

The database settings are defined directly in the app source:

- Banking app: `student` / `student123`
- Payroll app: `adi` / `pass123`

For your local environment, create suitable MySQL users or update the `DB_CONFIG` dictionary in the relevant app. Do not commit real production credentials.

## Sample activities

The repository demonstrates:

- File and JSON handling
- CSV processing
- Exception handling and rollback behavior
- MySQL CRUD operations
- Transactions and joins
- Banking account operations
- Payroll calculations
- Student performance analysis
- Streamlit tables, metrics, forms, and controls

## Notes

- Keep a sample data file beside the application that uses it.
- Run SQL and Streamlit commands from a terminal with MySQL and Python available in `PATH`.
- The PDFs in the repository contain Windows 11 setup instructions.
