"""
Small helper to execute initialize_database.sql using credentials from database_config.py
Usage (Windows cmd):
    python run_sql.py
It will read database_config.DB_CONFIG and run the SQL file in the same folder.
"""
import os
import sys
from pathlib import Path

try:
    from database_config import DB_CONFIG
except Exception as e:
    print("Could not import DB_CONFIG from database_config.py:", e)
    sys.exit(2)

try:
    import mysql.connector
    from mysql.connector import errorcode
except ImportError:
    print("Missing dependency: mysql-connector-python. Install with: pip install -r requirements.txt")
    sys.exit(2)

SQL_FILE = Path(__file__).with_name('initialize_database.sql')
if not SQL_FILE.exists():
    print(f"SQL file not found: {SQL_FILE}")
    sys.exit(1)

with SQL_FILE.open('r', encoding='utf-8') as f:
    sql = f.read()

# Connect
cfg = DB_CONFIG.copy()
# mysql-connector expects 'database' optional
try:
    conn = mysql.connector.connect(
        host=cfg.get('host', 'localhost'),
        user=cfg.get('user'),
        password=cfg.get('password'),
        port=cfg.get('port', 3306)
    )
except mysql.connector.Error as err:
    if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
        print('Access denied: check your username/password')
    else:
        print('Connection error:', err)
    sys.exit(3)

cursor = conn.cursor()

# Split statements by semicolon and execute those that are non-empty
# This is a simple splitter and won't handle delimiter changes or semicolons inside strings.
statements = [s.strip() for s in sql.split(';') if s.strip()]

for stmt in statements:
    try:
        cursor.execute(stmt)
    except mysql.connector.Error as err:
        print('Failed to execute statement:', err)
        print('Statement:', stmt[:200])
        conn.rollback()
        cursor.close()
        conn.close()
        sys.exit(4)

conn.commit()
cursor.close()
conn.close()
print('Database initialization SQL executed successfully.')
