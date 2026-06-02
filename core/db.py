# core/db.py
import os
import pyodbc

def get_sql_connection():
    return pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={os.getenv('DB_SERVER')};"
        f"DATABASE={os.getenv('DB_NAME')};"
        f"UID={os.getenv('DB_USER')};"
        f"PWD={os.getenv('DB_PASSWORD')};"
        "Encrypt=no;"
        "TrustServerCertificate=yes;"
    )

import os
print("PASSWORD:", os.getenv("DB_PASSWORD"))